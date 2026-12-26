#!/usr/bin/env python3
"""Parse raw Spark benchmark outputs, GC logs, explain plans, and async-profiler
collapsed stacks to produce summary.md, explain_diff.md, flamegraph_diff.md, and
self-contained differential HTML flamegraphs.

Pure Python 3 standard library — zero external dependencies.
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SCENARIOS = ["uncached", "cached_ram", "cached_evict"]
CHILDREN = ["clicks_by_region", "revenue_by_region", "refunds_by_user"]

DIFF_SPECS = [
    ("cpu", "uncached", "cached_ram", "diff_cpu_cached_ram_vs_uncached.html"),
    ("cpu", "uncached", "cached_evict", "diff_cpu_cached_evict_vs_uncached.html"),
    ("alloc", "uncached", "cached_ram", "diff_alloc_cached_ram_vs_uncached.html"),
    ("alloc", "uncached", "cached_evict", "diff_alloc_cached_evict_vs_uncached.html"),
]

CACHE_FRAME_REGEX = re.compile(
    r"(InMemoryTableScanExec|InMemoryRelation|DefaultCachedBatchSerializer|"
    r"CachedRDDBuilder|MemoryStore|ColumnBuilder|ColumnAccessor|ColumnarToRow|"
    r"BlockManager|G1\w*|GCThread\w*|Safepoint\w*|PSScavenge|PSMarkSweep|"
    r"\biterator\b|\bnext\b|\bhasNext\b)"
)

EXPLAIN_KEY_MARKERS = (
    "PushedFilters",
    "ReadSchema",
    "DataFilters",
    "PartitionFilters",
    "InMemoryTableScan",
    "InMemoryRelation",
)

ATTR_ID_RE = re.compile(r"#\d+[A-Z]?\b")
PLAN_TREE_PREFIX_RE = re.compile(r"^([\s|:]*)(?:\+- |:- )?(.*)$")
MORE_FIELDS_RE = re.compile(r"\.\.\.\s*(\d+)\s+more\s+fields")
LAMBDA_NORM_RE = re.compile(r"\$\$Lambda(?:\$\d+)?\.0x[0-9a-fA-F]+")

# Unified GC log regexes for JDK 17 (-Xlog:gc*,gc+heap=info:file=...:time,uptime,level,tags)
# Matches e.g.:
#   [...][1.234s][info][gc] GC(0) Pause Young (Normal) (G1 Evacuation Pause) 24M->11M(512M) 5.123ms
#   [...][2.500s][info][gc] GC(4) Pause Full (G1 Compaction Pause) 500M->410M(512M) 245.678ms
#   [...][2.600s][info][gc] GC(2) Pause Remark 290M->285M(512M) 3.456ms
# Note: pause label MUST allow digits (e.g. "G1" in "(G1 Evacuation Pause)").
GC_PAUSE_RE = re.compile(
    r"\[gc\s*\]\s*GC\((\d+)\)\s+(Pause\s+.+?)\s+"
    r"(\d+(?:\.\d+)?)([BKMG])->(\d+(?:\.\d+)?)([BKMG])\((\d+(?:\.\d+)?)([BKMG])\)\s+"
    r"(\d+(?:\.\d+)?)ms"
)

# Fallback for pause lines without heap transition summary (rare)
GC_PAUSE_SIMPLE_RE = re.compile(
    r"\[gc\s*\]\s*GC\((\d+)\)\s+(Pause\s+.+?)\s+(\d+(?:\.\d+)?)ms"
)

GC_HEAP_TRANSITION_RE = re.compile(
    r"\[gc[^\]]*\]\s*GC\((\d+)\)\s+.*?"
    r"(\d+(?:\.\d+)?)([BKMG])->(\d+(?:\.\d+)?)([BKMG])\((\d+(?:\.\d+)?)([BKMG])\)"
)

UNIT_TO_MB = {
    "B": 1.0 / (1024.0 * 1024.0),
    "K": 1.0 / 1024.0,
    "M": 1.0,
    "G": 1024.0,
}


def to_mb(value_str: str, unit: str) -> float:
    return float(value_str) * UNIT_TO_MB[unit]


def parse_kv_file(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.is_file():
        return data
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        data[key.strip()] = val.strip()
    return data


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_gc_log(path: Path) -> dict[str, Any]:
    seen_pauses: set[tuple[str, str]] = set()
    pause_durations: list[float] = []
    young_count = 0
    full_count = 0
    other_pause_count = 0
    peak_heap_used_mb = 0.0
    max_heap_capacity_mb = 0.0
    concurrent_cycles = 0

    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        # Count concurrent GC cycles separately (not STW pauses)
        if re.search(r"\[gc\s*\]\s*GC\(\d+\)\s+Concurrent\s+Mark\s+Cycle\s+\d", line):
            concurrent_cycles += 1

        m = GC_PAUSE_RE.search(line)
        if m:
            gc_id, pause_label, before_v, before_u, after_v, after_u, cap_v, cap_u, dur_ms_s = m.groups()
            key = (gc_id, pause_label.strip())
            if key not in seen_pauses:
                seen_pauses.add(key)
                dur = float(dur_ms_s)
                pause_durations.append(dur)
                if "Pause Full" in pause_label:
                    full_count += 1
                elif "Pause Young" in pause_label:
                    young_count += 1
                else:
                    other_pause_count += 1
            peak_heap_used_mb = max(peak_heap_used_mb, to_mb(before_v, before_u), to_mb(after_v, after_u))
            max_heap_capacity_mb = max(max_heap_capacity_mb, to_mb(cap_v, cap_u))
            continue

        ms = GC_PAUSE_SIMPLE_RE.search(line)
        if ms:
            gc_id, pause_label, dur_ms_s = ms.groups()
            key = (gc_id, pause_label.strip())
            if key not in seen_pauses:
                seen_pauses.add(key)
                pause_durations.append(float(dur_ms_s))
                if "Pause Full" in pause_label:
                    full_count += 1
                elif "Pause Young" in pause_label:
                    young_count += 1
                else:
                    other_pause_count += 1

        mh = GC_HEAP_TRANSITION_RE.search(line)
        if mh:
            _, bv, bu, av, au, cv, cu = mh.groups()
            peak_heap_used_mb = max(peak_heap_used_mb, to_mb(bv, bu), to_mb(av, au))
            max_heap_capacity_mb = max(max_heap_capacity_mb, to_mb(cv, cu))

    return {
        "pause_count": len(pause_durations),
        "young_count": young_count,
        "full_count": full_count,
        "other_pause_count": other_pause_count,
        "concurrent_cycles": concurrent_cycles,
        "total_pause_ms": sum(pause_durations),
        "max_pause_ms": max(pause_durations) if pause_durations else 0.0,
        "peak_heap_used_mb": peak_heap_used_mb,
        "max_heap_capacity_mb": max_heap_capacity_mb,
    }


def parse_collapsed(path: Path) -> tuple[dict[str, int], dict[str, int], int]:
    """Parse async-profiler collapsed stack format (`frame1;frame2;... count`).

    Returns:
      stacks: map of exact stack string -> total sample count
      inclusive_frames: map of unique frame name -> inclusive sample count
                        (deduplicated per stack line to avoid recursive double counting)
      total_samples: sum of all sample counts
    """
    stacks: dict[str, int] = defaultdict(int)
    inclusive_frames: dict[str, int] = defaultdict(int)
    total_samples = 0

    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = line.rsplit(" ", 1)
        if len(parts) != 2:
            continue
        stack_str, count_str = parts
        try:
            count = int(count_str)
        except ValueError:
            continue
        if count <= 0:
            continue
        norm_frames = [
            LAMBDA_NORM_RE.sub("$$Lambda$*", f)
            for f in stack_str.split(";")
            if f
        ]
        if not norm_frames:
            continue
        norm_stack = ";".join(norm_frames)
        stacks[norm_stack] += count
        total_samples += count
        for frame in set(norm_frames):
            inclusive_frames[frame] += count

    return dict(stacks), dict(inclusive_frames), total_samples


def count_kernel_samples(cpu_stacks: dict[str, int]) -> int:
    total = 0
    for stack_str, cnt in cpu_stacks.items():
        if any(frame.endswith("_[k]") for frame in stack_str.split(";")):
            total += cnt
    return total


def verify_outputs(outputs_by_scenario: dict[str, dict[str, Any]]) -> tuple[bool, list[str]]:
    base_name = "uncached"
    base_children = outputs_by_scenario[base_name]["children"]
    issues: list[str] = []

    for scenario in SCENARIOS:
        if scenario == base_name:
            continue
        cur_children = outputs_by_scenario[scenario]["children"]
        for child in CHILDREN:
            if child not in base_children or child not in cur_children:
                issues.append(f"{scenario}.{child}: missing child output")
                continue
            b = base_children[child]
            c = cur_children[child]
            if child == "clicks_by_region":
                if b != c:
                    issues.append(f"{scenario}.{child}: mismatch (base len={len(b)}, cur len={len(c)})")
            elif child == "revenue_by_region":
                if len(b) != len(c):
                    issues.append(f"{scenario}.{child}: row count mismatch ({len(b)} vs {len(c)})")
                else:
                    for idx, (br, cr) in enumerate(zip(b, c)):
                        if br.get("region") != cr.get("region"):
                            issues.append(f"{scenario}.{child}[{idx}]: region mismatch {br.get('region')} vs {cr.get('region')}")
                            break
                        ba = float(br.get("total_amount", 0.0))
                        ca = float(cr.get("total_amount", 0.0))
                        if not math.isclose(ba, ca, rel_tol=0.0, abs_tol=1e-9):
                            issues.append(f"{scenario}.{child}[{idx}] ({br.get('region')}): amount mismatch {ba} vs {ca}")
                            break
            elif child == "refunds_by_user":
                for field in ("rowCount", "sumOfCounts", "sha256", "top50Rows"):
                    if b.get(field) != c.get(field):
                        issues.append(f"{scenario}.{child}.{field}: mismatch ({b.get(field)!r} vs {c.get(field)!r})")

    return len(issues) == 0, issues


def fmt_bytes(n: float | int) -> str:
    val = float(n)
    if val == 0:
        return "0 B"
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(val) < 1024.0 or unit == "TiB":
            if unit == "B":
                return f"{int(val)} B"
            return f"{val:.2f} {unit}"
        val /= 1024.0
    return f"{val:.2f} TiB"


def fmt_num(n: float | int) -> str:
    return f"{int(round(n)):,}"


def short_frame(name: str, max_len: int = 80) -> str:
    cleaned = name.replace("|", "\\|")
    if len(cleaned) <= max_len:
        return cleaned
    return "..." + cleaned[-(max_len - 3):]


def check_disk_spill(metrics: dict[str, dict[str, Any]]) -> list[str]:
    violations: list[str] = []
    for s in SCENARIOS:
        totals = metrics[s]["totals"]
        storage = metrics[s]["storage"]
        if totals.get("diskBytesSpilled", 0) != 0:
            violations.append(f"{s}: totals.diskBytesSpilled={totals['diskBytesSpilled']}")
        if storage.get("finalDiskSizeBytes", 0) != 0:
            violations.append(f"{s}: storage.finalDiskSizeBytes={storage['finalDiskSizeBytes']}")
        if storage.get("rddBlockDiskSpills", 0) != 0:
            violations.append(f"{s}: storage.rddBlockDiskSpills={storage['rddBlockDiskSpills']}")
        for snap in storage.get("snapshots", []):
            if snap.get("diskSizeBytes", 0) != 0:
                violations.append(f"{s} ({snap.get('child')}): snapshot.diskSizeBytes={snap['diskSizeBytes']}")
    return violations


def build_summary_md(
    results_dir: Path,
    profiler_mode: dict[str, str],
    run_config: dict[str, str],
    timings: dict[str, dict[str, Any]],
    metrics: dict[str, dict[str, Any]],
    gc_stats: dict[str, dict[str, Any]],
    kernel_samples: dict[str, int],
    equiv_ok: bool,
    equiv_issues: list[str],
    spill_violations: list[str],
) -> str:
    lines: list[str] = []
    lines.append("# Spark Auto-Cache Benchmark Summary")
    lines.append("")

    lines.append("## Run Metadata & Invariant Checks")
    lines.append("")
    lines.append("| Field | Value |")
    lines.append("| --- | --- |")
    lines.append(f"| Profiler CPU event | `{profiler_mode.get('event', 'unknown')}` |")
    lines.append(f"| Profiler alloc interval | `{profiler_mode.get('alloc', 'unknown')}` |")
    lines.append(f"| Profiler mode note | {profiler_mode.get('reason', 'n/a')} |")
    lines.append(
        "| Kernel `[k]` CPU samples (uncached / cached_ram / cached_evict) | "
        f"{kernel_samples.get('uncached', 0):,} / {kernel_samples.get('cached_ram', 0):,} / {kernel_samples.get('cached_evict', 0):,} |"
    )
    lines.append(f"| JFR converter | `{profiler_mode.get('converter', 'unknown')}` |")
    lines.append(f"| Diff flamegraph generator | `{profiler_mode.get('diff_generator', 'unknown')}` |")
    if run_config:
        lines.append(f"| Dataset | `{run_config.get('num_rows', '?')}` rows x `{run_config.get('num_cols', '?')}` cols (`{run_config.get('data_dir', '?')}`) |")
        lines.append(f"| Heap config | `RAM_XMX={run_config.get('ram_xmx', '?')}`, `EVICT_XMX={run_config.get('evict_xmx', '?')}` |")
        lines.append(f"| Spark master | `{run_config.get('spark_master', '?')}` |")
        lines.append(f"| Java | `{run_config.get('java_version', '?')}` |")
    lines.append(f"| Output equivalence (all 3 scenarios) | **{'PASS' if equiv_ok else 'FAIL'}** |")
    lines.append(f"| Zero disk spill invariant (`MEMORY_ONLY`) | **{'PASS' if not spill_violations else 'FAIL'}** |")
    lines.append("")

    if equiv_issues:
        lines.append("### Output Equivalence Mismatches")
        for issue in equiv_issues:
            lines.append(f"- {issue}")
        lines.append("")

    if spill_violations:
        lines.append("### Disk Spill Violations")
        for v in spill_violations:
            lines.append(f"- {v}")
        lines.append("")

    # Main comparison table
    base_wall = float(timings["uncached"]["totalWallTimeMs"])

    def row(label: str, vals: list[str]) -> str:
        return f"| {label} | " + " | ".join(vals) + " |"

    lines.append("## Scenario Comparison")
    lines.append("")
    lines.append("| Metric | `uncached` | `cached_ram` | `cached_evict` |")
    lines.append("| --- | ---: | ---: | ---: |")

    def get_vals(fn) -> list[str]:
        return [fn(s) for s in SCENARIOS]

    lines.append(row("autoCache / storageLevel", get_vals(lambda s: f"`{timings[s]['autoCache']}` / `{timings[s]['storageLevel']}`")))
    lines.append(row("JVM `-Xmx` (maxMemory)", get_vals(lambda s: f"{timings[s]['sparkConfig']['jvmMaxMemoryBytes'] / (1024*1024):.0f} MiB")))
    lines.append(row("`spark.memory.fraction` / `storageFraction`", get_vals(lambda s: f"{timings[s]['sparkConfig']['spark.memory.fraction']} / {timings[s]['sparkConfig']['spark.memory.storageFraction']}")))
    lines.append(row("Total Wall Time (ms / s)", get_vals(lambda s: f"{timings[s]['totalWallTimeMs']:.1f} ms ({timings[s]['totalWallTimeMs']/1000.0:.2f} s)")))
    lines.append(row("Slowdown vs `uncached`", get_vals(lambda s: f"{timings[s]['totalWallTimeMs'] / base_wall:.2f}x" if base_wall > 0 else "n/a")))
    for child in CHILDREN:
        lines.append(row(f"Child: `{child}` (ms)", get_vals(lambda s, c=child: f"{timings[s]['children'][c]:.1f}")))
    lines.append(row("Spark Executor Run Time (ms)", get_vals(lambda s: fmt_num(metrics[s]["totals"]["executorRunTimeMs"]))))
    lines.append(row("Spark Executor CPU Time (ms)", get_vals(lambda s: f"{metrics[s]['totals']['executorCpuTimeMs']:.1f}")))
    lines.append(row("Spark Task GC Time (ms)", get_vals(lambda s: fmt_num(metrics[s]["totals"]["jvmGCTimeMs"]))))
    lines.append(row("`gc.log` STW Pause Count (Y / F / O)", get_vals(lambda s: f"{gc_stats[s]['pause_count']} ({gc_stats[s]['young_count']} / {gc_stats[s]['full_count']} / {gc_stats[s]['other_pause_count']})")))
    lines.append(row("`gc.log` Total Pause (ms)", get_vals(lambda s: f"{gc_stats[s]['total_pause_ms']:.1f}")))
    lines.append(row("`gc.log` Max Pause (ms)", get_vals(lambda s: f"{gc_stats[s]['max_pause_ms']:.1f}")))
    lines.append(row("`gc.log` GC % of Wall Time", get_vals(lambda s: f"{(gc_stats[s]['total_pause_ms'] / timings[s]['totalWallTimeMs'] * 100.0):.2f}%" if timings[s]["totalWallTimeMs"] > 0 else "n/a")))
    lines.append(row(
        "Peak Heap Used (MiB / % of maxMem)",
        get_vals(lambda s: (
            f"{gc_stats[s]['peak_heap_used_mb']:.1f} MiB "
            f"({gc_stats[s]['peak_heap_used_mb'] / (timings[s]['sparkConfig']['jvmMaxMemoryBytes'] / (1024*1024)) * 100.0:.1f}%)"
            if timings[s]["sparkConfig"]["jvmMaxMemoryBytes"] > 0 else f"{gc_stats[s]['peak_heap_used_mb']:.1f} MiB"
        )),
    ))
    lines.append(row("`gc.log` Max Heap Capacity (MiB)", get_vals(lambda s: f"{gc_stats[s]['max_heap_capacity_mb']:.1f}")))
    lines.append(row("Memory Bytes Spilled", get_vals(lambda s: fmt_bytes(metrics[s]["totals"]["memoryBytesSpilled"]))))
    lines.append(row("**Disk Bytes Spilled**", get_vals(lambda s: f"**{fmt_bytes(metrics[s]['totals']['diskBytesSpilled'])}**")))
    lines.append(row("Input Bytes Read (Parquet + Cache)", get_vals(lambda s: fmt_bytes(metrics[s]["totals"]["inputBytesRead"]))))
    lines.append(row("Input Records Read", get_vals(lambda s: fmt_num(metrics[s]["totals"]["inputRecordsRead"]))))
    lines.append(row("Shuffle Read / Write Bytes", get_vals(lambda s: f"{fmt_bytes(metrics[s]['totals']['shuffleReadBytes'])} / {fmt_bytes(metrics[s]['totals']['shuffleWriteBytes'])}")))
    lines.append(row("Cached Partitions (max / final)", get_vals(lambda s: f"{metrics[s]['storage']['cachedPartitionsMax']} / {metrics[s]['storage']['cachedPartitionsFinal']}")))
    lines.append(row("Max Live RDD Mem", get_vals(lambda s: fmt_bytes(metrics[s]["storage"]["maxLiveRddMemBytes"]))))
    lines.append(row("Final RDD Disk Size", get_vals(lambda s: fmt_bytes(metrics[s]["storage"]["finalDiskSizeBytes"]))))
    lines.append(row("RDD Block Cache Adds", get_vals(lambda s: fmt_num(metrics[s]["storage"]["rddBlockCacheAdds"]))))
    lines.append(row("RDD Block Evictions / Drops", get_vals(lambda s: fmt_num(metrics[s]["storage"]["rddBlockEvictionsOrDrops"]))))
    lines.append(row("RDD Block Disk Spills", get_vals(lambda s: fmt_num(metrics[s]["storage"]["rddBlockDiskSpills"]))))
    lines.append("")
    lines.append("> Note: Spark's `TaskMetrics.inputMetrics.bytesRead` sums both Parquet scan bytes and `InMemoryTableScan` `BlockManager` cached-batch reads, so `cached_ram` can show higher total `Input Bytes Read` than `cached_evict` even when `cached_evict` re-scans more Parquet records (see Per-Stage Summary below).")
    lines.append("")

    # Per-child timing breakdown table
    lines.append("## Per-Child Timing Breakdown")
    lines.append("")
    lines.append("| Child Query | `uncached` (ms) | `cached_ram` (ms) | `cached_ram / uncached` | `cached_evict` (ms) | `cached_evict / uncached` |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for child in CHILDREN:
        u = float(timings["uncached"]["children"][child])
        r = float(timings["cached_ram"]["children"][child])
        e = float(timings["cached_evict"]["children"][child])
        rr = f"{r / u:.2f}x" if u > 0 else "n/a"
        er = f"{e / u:.2f}x" if u > 0 else "n/a"
        lines.append(f"| `{child}` | {u:.1f} | {r:.1f} | {rr} | {e:.1f} | {er} |")
    lines.append("")

    # Per-child RDD storage snapshot table
    lines.append("## Per-Child RDD Storage Snapshots")
    lines.append("")
    lines.append("| Scenario | After Child | Cached / Total Partitions | Mem Size | Disk Size | Driver Remaining / Max Mem |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: |")
    for s in SCENARIOS:
        snaps = metrics[s]["storage"].get("snapshots", [])
        for snap in snaps:
            ems = snap.get("executorMemoryStatus", {})
            driver_info = ems.get("driver") or (next(iter(ems.values())) if ems else {})
            rem = fmt_bytes(driver_info.get("remainingMemBytes", 0)) if driver_info else "n/a"
            mx = fmt_bytes(driver_info.get("maxMemBytes", 0)) if driver_info else "n/a"
            lines.append(
                f"| `{s}` | `{snap['child']}` | "
                f"{snap['numCachedPartitions']} / {snap['numPartitions']} | "
                f"{fmt_bytes(snap['memSizeBytes'])} | {fmt_bytes(snap['diskSizeBytes'])} | "
                f"{rem} / {mx} |"
            )
    lines.append("")

    # Compact per-stage table
    lines.append("## Per-Stage Summary")
    lines.append("")
    lines.append("| Scenario | Stage | Tasks | Run (ms) | CPU (ms) | Task GC (ms) | Input Bytes | Input Rows | Mem Spill | Disk Spill |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for s in SCENARIOS:
        for st in metrics[s].get("stages", []):
            cpu_ms = st.get("executorCpuTimeNs", 0) / 1_000_000.0
            lines.append(
                f"| `{s}` | {st['stageId']} | {st['numTasks']} | "
                f"{fmt_num(st['executorRunTimeMs'])} | {cpu_ms:.1f} | "
                f"{fmt_num(st['jvmGCTimeMs'])} | {fmt_bytes(st['inputBytesRead'])} | "
                f"{fmt_num(st['inputRecordsRead'])} | {fmt_bytes(st['memoryBytesSpilled'])} | "
                f"{fmt_bytes(st['diskBytesSpilled'])} |"
            )
    lines.append("")

    # Related report links
    lines.append("## Related Reports")
    lines.append("")
    lines.append("- Physical plan diffs: [explain_diff.md](explain_diff.md)")
    lines.append("- Flamegraphs & CPU/Alloc delta tables: [flamegraph_diff.md](flamegraph_diff.md)")
    lines.append("")

    return "\n".join(lines)


def _extract_final_plan_lines(plan_text: str) -> list[str]:
    final_lines: list[str] = []
    in_final = False
    for line in plan_text.splitlines():
        if "== Final Plan ==" in line:
            in_final = True
            continue
        if in_final and "== Initial Plan ==" in line:
            break
        if in_final and line.strip():
            final_lines.append(line)
    if final_lines:
        return final_lines

    phys_lines: list[str] = []
    in_phys = False
    for line in plan_text.splitlines():
        if "== Physical Plan ==" in line:
            in_phys = True
            continue
        if in_phys and line.strip() and not line.strip().startswith("AdaptiveSparkPlan"):
            phys_lines.append(line)
    return phys_lines


def _summarize_col_list(bracket_content: str) -> tuple[int, str]:
    more = 0
    m_more = MORE_FIELDS_RE.search(bracket_content)
    if m_more:
        more = int(m_more.group(1))
        bracket_content = MORE_FIELDS_RE.sub("", bracket_content)
    cols = [c.strip() for c in bracket_content.split(",") if c.strip()]
    total = len(cols) + more
    if total <= 5:
        return total, f"{total} cols: [{', '.join(cols)}]"
    preview = ", ".join(cols[:2]) if len(cols) >= 2 else ", ".join(cols)
    return total, f"ALL {total} cols ({preview}, ...)"


def _sanitize_mermaid_label(text: str) -> str:
    return text.replace('"', "'").replace("<", "(").replace(">", ")")


def _format_plan_operator(raw_op: str) -> tuple[str, str | None]:
    op = ATTR_ID_RE.sub("", raw_op).strip()

    if "FileScan parquet" in op:
        col_m = re.search(r"FileScan parquet\s*\[([^\]]+)\]", op)
        total_cols, col_summary = _summarize_col_list(col_m.group(1)) if col_m else (0, "unknown cols")
        pf_m = re.search(r"PushedFilters:\s*(\[[^\]]*\])", op)
        df_m = re.search(r"DataFilters:\s*(\[[^\]]*\])", op)
        pushed = pf_m.group(1) if pf_m else "[]"
        data_f = df_m.group(1) if df_m else "[]"
        label = f"FileScan parquet\\nReadSchema: {col_summary}\\nPushedFilters: {pushed}"
        if pushed == "[]" and data_f == "[]":
            label += " | DataFilters: []"
        style = "good" if (pushed != "[]" and 0 < total_cols <= 10) else "bad"
        return _sanitize_mermaid_label(label), style

    if "InMemoryRelation" in op:
        col_m = re.search(r"InMemoryRelation\s*\[([^\]]+)\]", op)
        _, col_summary = _summarize_col_list(col_m.group(1)) if col_m else (0, "unknown cols")
        sl_m = re.search(r"(StorageLevel\([^)]*\))", op)
        sl_str = sl_m.group(1) if sl_m else "StorageLevel(memory)"
        label = f"InMemoryRelation (CACHE BARRIER)\\nMaterializes {col_summary}\\n{sl_str}"
        return _sanitize_mermaid_label(label), "bad"

    if "InMemoryTableScan" in op:
        brackets = re.findall(r"\[[^\]]*\]", op)
        cols = brackets[0] if len(brackets) >= 1 else "[]"
        filters = brackets[1] if len(brackets) >= 2 else "[]"
        label = f"InMemoryTableScan\\nOutput: {cols}\\nFilters: {filters}"
        return _sanitize_mermaid_label(label), "warn"

    if op.startswith("Exchange "):
        cleaned = re.sub(r",\s*ENSURE_REQUIREMENTS.*", "", op)
        cleaned = cleaned.replace(" NULLS FIRST", "").replace(" NULLS LAST", "")
        return _sanitize_mermaid_label(cleaned), None

    if "HashAggregate(" in op:
        cleaned = re.sub(r",\s*output=\[[^\]]*\]", "", op)
        return _sanitize_mermaid_label(cleaned), None

    if "Sort [" in op:
        cleaned = re.sub(r",\s*true,\s*\d+$", "", op)
        cleaned = cleaned.replace(" NULLS FIRST", "").replace(" NULLS LAST", "")
        return _sanitize_mermaid_label(cleaned), None

    if len(op) > 95:
        op = op[:92] + "..."
    return _sanitize_mermaid_label(op), None


def parse_final_plan_tree(
    plan_text: str,
) -> tuple[list[tuple[str, str, str | None]], list[tuple[str, str]]]:
    """Parse Spark's Final Plan tree into (nodes, data_flow_edges).

    Spark prints plans root-first (output at top, FileScan at bottom).
    Returned nodes and edges are oriented in data-flow order (FileScan -> output).
    """
    plan_lines = _extract_final_plan_lines(plan_text)
    parsed: list[tuple[int, str, str, str | None]] = []
    edges: list[tuple[str, str]] = []
    stack: list[tuple[int, str]] = []

    for idx, line in enumerate(plan_lines):
        m = PLAN_TREE_PREFIX_RE.match(line)
        if not m:
            continue
        body = m.group(2).strip()
        if not body:
            continue
        depth = m.start(2)
        node_key = f"N{idx}"
        label, style = _format_plan_operator(body)
        parsed.append((idx, node_key, label, style))

        while stack and stack[-1][0] >= depth:
            stack.pop()
        if stack:
            parent_key = stack[-1][1]
            # Data flows from child (deeper/leaf) to parent (shallower/root)
            edges.append((node_key, parent_key))
        stack.append((depth, node_key))

    # Emit leaf-first so Mermaid flowchart TD places FileScan at top -> Sort at bottom
    nodes = [(nk, lbl, st) for _, nk, lbl, st in reversed(parsed)]
    data_edges = list(reversed(edges))
    return nodes, data_edges


def build_explain_mermaid(
    child: str,
    plans: dict[str, str],
    timings: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    trees: dict[str, tuple[list[tuple[str, str, str | None]], list[tuple[str, str]]]] = {}
    for s in SCENARIOS:
        trees[s] = parse_final_plan_tree(plans.get(s, ""))

    def child_ms_str(scenario: str) -> str:
        if not timings or scenario not in timings:
            return ""
        val = timings[scenario].get("children", {}).get(child)
        return f"{val:,.1f} ms" if val is not None else ""

    # Compare normalized cached_ram vs cached_evict plans; merge subgraph when identical
    ram_sig = ([(lbl, st) for _, lbl, st in trees["cached_ram"][0]], trees["cached_ram"][1])
    evict_sig = ([(lbl, st) for _, lbl, st in trees["cached_evict"][0]], trees["cached_evict"][1])

    groups: list[tuple[str, str, tuple[list[tuple[str, str, str | None]], list[tuple[str, str]]]]] = []
    u_ms = child_ms_str("uncached")
    u_title = f"uncached ({u_ms})" if u_ms else "uncached"
    groups.append(("U", u_title, trees["uncached"]))

    if ram_sig == evict_sig:
        r_ms = child_ms_str("cached_ram")
        e_ms = child_ms_str("cached_evict")
        if r_ms and e_ms:
            c_title = f"cached_ram ({r_ms}) / cached_evict ({e_ms}) — identical plan"
        else:
            c_title = "cached_ram / cached_evict — identical plan"
        groups.append(("C", c_title, trees["cached_ram"]))
    else:
        for prefix, s in (("R", "cached_ram"), ("E", "cached_evict")):
            ms = child_ms_str(s)
            groups.append((prefix, f"{s} ({ms})" if ms else s, trees[s]))

    style_map = {
        "good": "fill:#e6f4ea,stroke:#1e8e3e,color:#111",
        "bad": "fill:#fce8e6,stroke:#d93025,color:#111",
        "warn": "fill:#fef7e0,stroke:#f9ab00,color:#111",
    }

    out = ["```mermaid", "flowchart TD"]
    style_lines: list[str] = []
    for prefix, title, (nodes, edges) in groups:
        if not nodes:
            continue
        out.append(f'    subgraph {prefix}["{_sanitize_mermaid_label(title)}"]')
        for nk, lbl, st in nodes:
            nid = f"{prefix}_{nk}"
            out.append(f'        {nid}["{lbl}"]')
            if st in style_map:
                style_lines.append(f"    style {nid} {style_map[st]}")
        for src, dst in edges:
            out.append(f"        {prefix}_{src} --> {prefix}_{dst}")
        out.append("    end")
    out.extend(style_lines)
    out.append("```")
    return out


def extract_plan_markers(plan_text: str) -> list[str]:
    scope_lines = _extract_final_plan_lines(plan_text)
    candidates = scope_lines if scope_lines else plan_text.splitlines()
    hits: list[str] = []
    seen: set[str] = set()
    for line in candidates:
        if any(marker in line for marker in EXPLAIN_KEY_MARKERS):
            stripped = line.strip()
            if stripped not in seen:
                seen.add(stripped)
                hits.append(stripped)
    return hits


def build_explain_diff_md(
    raw_dir: Path,
    timings: dict[str, dict[str, Any]] | None = None,
) -> str:
    lines: list[str] = []
    lines.append("# Spark Physical Plan Diff (`explain_diff.md`)")
    lines.append("")
    lines.append(
        "Side-by-side Mermaid physical plan graphs (parsed from `== Final Plan ==`), "
        "key markers (`PushedFilters`, `ReadSchema`, `DataFilters`, `PartitionFilters`, "
        "`InMemoryTableScan`, `InMemoryRelation`), and unified diffs against `uncached`."
    )
    lines.append("")

    for child in CHILDREN:
        plans: dict[str, str] = {}
        for s in SCENARIOS:
            p = raw_dir / s / f"explain_{child}.txt"
            plans[s] = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""

        lines.append(f"## `{child}`")
        lines.append("")
        lines.append("### Physical Plan Graph (`== Final Plan ==`)")
        lines.append("")
        lines.extend(build_explain_mermaid(child, plans, timings=timings))
        lines.append("")
        lines.append("### Key Plan Lines")
        lines.append("")
        for s in SCENARIOS:
            lines.append(f"**`{s}`**:")
            markers = extract_plan_markers(plans[s])
            if markers:
                lines.append("```text")
                for m in markers:
                    lines.append(m)
                lines.append("```")
            else:
                lines.append("- (none matched)")
            lines.append("")

        base_lines = plans["uncached"].splitlines(keepends=False)
        for target in ("cached_ram", "cached_evict"):
            target_lines = plans[target].splitlines(keepends=False)
            diff_lines = list(
                difflib.unified_diff(
                    base_lines,
                    target_lines,
                    fromfile=f"uncached/explain_{child}.txt",
                    tofile=f"{target}/explain_{child}.txt",
                    lineterm="",
                )
            )
            lines.append(f"### Unified Diff: `uncached` vs `{target}`")
            lines.append("")
            if diff_lines:
                lines.append("```diff")
                lines.extend(diff_lines)
                lines.append("```")
            else:
                lines.append("_(no textual difference)_")
            lines.append("")

    return "\n".join(lines)


def generate_diff_flamegraph_html(
    out_path: Path,
    title: str,
    base_label: str,
    target_label: str,
    base_stacks: dict[str, int],
    target_stacks: dict[str, int],
    base_total: int,
    target_total: int,
) -> None:
    """Generate a self-contained, interactive Brendan Gregg-style differential
    HTML flamegraph from two collapsed stack maps.

    Width reflects target samples (so regressions pop out visually); color
    encodes relative share delta between target and base:
      red  = hotter in target (% share increased vs base)
      blue = cooler in target (% share decreased vs base)
    Also includes a toggle to show only positive delta samples (target - base).
    """

    def make_node(name: str) -> dict[str, Any]:
        return {"n": name, "b": 0, "t": 0, "c": {}}

    root = make_node("all")
    for stack_str, cnt in base_stacks.items():
        node = root
        node["b"] += cnt
        for frame in stack_str.split(";"):
            if not frame:
                continue
            nxt = node["c"].get(frame)
            if nxt is None:
                nxt = make_node(frame)
                node["c"][frame] = nxt
            nxt["b"] += cnt
            node = nxt

    for stack_str, cnt in target_stacks.items():
        node = root
        node["t"] += cnt
        for frame in stack_str.split(";"):
            if not frame:
                continue
            nxt = node["c"].get(frame)
            if nxt is None:
                nxt = make_node(frame)
                node["c"][frame] = nxt
            nxt["t"] += cnt
            node = nxt

    def compact(node: dict[str, Any]) -> list[Any]:
        children = [compact(ch) for ch in node["c"].values() if ch["t"] > 0 or ch["b"] > 0]
        children.sort(key=lambda x: x[0])
        return [node["n"], node["b"], node["t"], children]

    tree_json = json.dumps(compact(root), separators=(",", ":")).replace("</", "<\\/")
    esc_title = html.escape(title)
    esc_base = html.escape(base_label)
    esc_target = html.escape(target_label)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc_title}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 14px; background: #fafafa; color: #222; }}
  h1 {{ font-size: 18px; margin: 0 0 6px 0; }}
  .meta {{ font-size: 12px; color: #555; margin-bottom: 10px; }}
  .controls {{ display: flex; gap: 8px; align-items: center; margin-bottom: 10px; flex-wrap: wrap; }}
  button, input {{ font-size: 12px; padding: 4px 8px; border: 1px solid #bbb; border-radius: 4px; background: #fff; }}
  button {{ cursor: pointer; }}
  button.active {{ background: #222; color: #fff; border-color: #222; }}
  .legend {{ display: inline-flex; align-items: center; gap: 6px; font-size: 11px; margin-left: auto; }}
  .swatch {{ width: 12px; height: 12px; display: inline-block; border: 1px solid #999; }}
  #chart {{ position: relative; width: 100%; border: 1px solid #ddd; background: #fff; overflow-x: hidden; min-height: 200px; }}
  .frame {{ position: absolute; height: 18px; box-sizing: border-box; border: 1px solid rgba(255,255,255,0.65); overflow: hidden; white-space: nowrap; font-size: 11px; line-height: 16px; padding-left: 3px; cursor: pointer; color: #111; }}
  .frame:hover {{ outline: 1px solid #000; z-index: 10; }}
  .frame.match {{ outline: 2px solid #9b00e8; z-index: 5; }}
  #tooltip {{ position: fixed; pointer-events: none; display: none; background: rgba(20,20,20,0.93); color: #fff; padding: 6px 9px; border-radius: 4px; font-size: 12px; max-width: 720px; word-break: break-all; z-index: 1000; }}
  #status {{ font-size: 12px; color: #333; margin-top: 6px; font-family: monospace; }}
</style>
</head>
<body>
<h1>{esc_title}</h1>
<div class="meta">Base: <b>{esc_base}</b> ({base_total:,} samples) &nbsp;|&nbsp; Target: <b>{esc_target}</b> ({target_total:,} samples) &nbsp;|&nbsp; Generated from collapsed stacks (Brendan Gregg differential coloring: red = grew in target, blue = shrank in target)</div>
<div class="controls">
  <button id="modeTarget" class="active">Target width (diff-colored)</button>
  <button id="modeDelta">Positive delta only (target - base)</button>
  <button id="resetZoom">Reset zoom</button>
  <input id="search" type="text" placeholder="Search frame..." size="28">
  <span class="legend">
    <span class="swatch" style="background:rgb(60,120,240)"></span> shrank
    <span class="swatch" style="background:rgb(245,245,245)"></span> unchanged
    <span class="swatch" style="background:rgb(240,70,50)"></span> grew
  </span>
</div>
<div id="chart"></div>
<div id="status">Click any frame to zoom. Hover for exact base / target / delta counts.</div>
<div id="tooltip"></div>
<script>
const ROOT = {tree_json};
const BASE_TOTAL = {base_total};
const TARGET_TOTAL = {target_total};
const ROW_H = 18;
let mode = "target";
let zoomNode = ROOT;
let searchTerm = "";

function nodeWidthVal(n) {{
  return mode === "target" ? n[2] : Math.max(0, n[2] - n[1]);
}}

function diffColor(b, t) {{
  const bp = BASE_TOTAL > 0 ? b / BASE_TOTAL : 0;
  const tp = TARGET_TOTAL > 0 ? t / TARGET_TOTAL : 0;
  const d = tp - bp;
  const denom = Math.max(bp, tp, 1e-6);
  const ratio = Math.max(-1, Math.min(1, d / denom));
  if (ratio >= 0) {{
    const g = Math.round(245 - ratio * 175);
    const bl = Math.round(245 - ratio * 195);
    return `rgb(245,${{g}},${{bl}})`;
  }} else {{
    const a = -ratio;
    const r = Math.round(245 - a * 185);
    const g = Math.round(245 - a * 125);
    return `rgb(${{r}},${{g}},245)`;
  }}
}}

function render() {{
  const chart = document.getElementById("chart");
  chart.innerHTML = "";
  const totalW = chart.clientWidth || 1200;
  const zoomVal = nodeWidthVal(zoomNode);
  if (zoomVal <= 0) {{
    chart.style.height = "60px";
    chart.innerHTML = "<div style='padding:12px;font-size:12px;color:#666'>No positive samples under selected node in this mode.</div>";
    return;
  }}
  let maxDepth = 0;
  const frag = document.createDocumentFragment();
  const term = searchTerm.toLowerCase();

  function walk(node, depth, x, w) {{
    if (w < 0.8) return;
    if (depth > maxDepth) maxDepth = depth;
    const div = document.createElement("div");
    div.className = "frame";
    if (term && node[0].toLowerCase().includes(term)) div.classList.add("match");
    div.style.left = x + "px";
    div.style.top = (depth * ROW_H) + "px";
    div.style.width = Math.max(1, w) + "px";
    div.style.background = diffColor(node[1], node[2]);
    if (w > 28) div.textContent = node[0];
    div.addEventListener("mouseenter", (e) => showTip(e, node));
    div.addEventListener("mousemove", moveTip);
    div.addEventListener("mouseleave", hideTip);
    div.addEventListener("click", (e) => {{ e.stopPropagation(); zoomNode = node; render(); }});
    frag.appendChild(div);

    let cx = x;
    const children = node[3];
    for (let i = 0; i < children.length; i++) {{
      const ch = children[i];
      const cw = (nodeWidthVal(ch) / nodeWidthVal(node)) * w;
      if (cw >= 0.8) walk(ch, depth + 1, cx, cw);
      cx += cw;
    }}
  }}

  walk(zoomNode, 0, 0, totalW);
  chart.style.height = ((maxDepth + 1) * ROW_H + 6) + "px";
  chart.appendChild(frag);
  document.getElementById("status").textContent =
    `Zoom: ${{zoomNode[0]}} | base=${{zoomNode[1].toLocaleString()}} (${{(BASE_TOTAL?zoomNode[1]/BASE_TOTAL*100:0).toFixed(2)}}%) | target=${{zoomNode[2].toLocaleString()}} (${{(TARGET_TOTAL?zoomNode[2]/TARGET_TOTAL*100:0).toFixed(2)}}%)`;
}}

const tip = document.getElementById("tooltip");
function showTip(e, node) {{
  const bp = BASE_TOTAL > 0 ? node[1] / BASE_TOTAL * 100 : 0;
  const tp = TARGET_TOTAL > 0 ? node[2] / TARGET_TOTAL * 100 : 0;
  const ds = node[2] - node[1];
  const dp = tp - bp;
  const sign = ds >= 0 ? "+" : "";
  const psign = dp >= 0 ? "+" : "";
  tip.innerHTML = `<b>${{node[0].replace(/</g,"&lt;")}}</b><br>base: ${{node[1].toLocaleString()}} (${{bp.toFixed(2)}}%)<br>target: ${{node[2].toLocaleString()}} (${{tp.toFixed(2)}}%)<br>delta: ${{sign}}${{ds.toLocaleString()}} (${{psign}}${{dp.toFixed(2)}} pp)`;
  tip.style.display = "block";
  moveTip(e);
}}
function moveTip(e) {{
  const x = Math.min(window.innerWidth - 420, e.clientX + 12);
  const y = Math.min(window.innerHeight - 100, e.clientY + 12);
  tip.style.left = Math.max(4, x) + "px";
  tip.style.top = Math.max(4, y) + "px";
}}
function hideTip() {{ tip.style.display = "none"; }}

document.getElementById("modeTarget").onclick = () => {{
  mode = "target";
  document.getElementById("modeTarget").classList.add("active");
  document.getElementById("modeDelta").classList.remove("active");
  render();
}};
document.getElementById("modeDelta").onclick = () => {{
  mode = "delta";
  document.getElementById("modeDelta").classList.add("active");
  document.getElementById("modeTarget").classList.remove("active");
  render();
}};
document.getElementById("resetZoom").onclick = () => {{ zoomNode = ROOT; render(); }};
document.getElementById("search").oninput = (e) => {{ searchTerm = e.target.value; render(); }};
window.addEventListener("resize", render);
render();
</script>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")


def build_frame_delta_table(
    base_frames: dict[str, int],
    target_frames: dict[str, int],
    base_total: int,
    target_total: int,
    filter_cache_only: bool = False,
    limit: int = 15,
) -> list[str]:
    all_frames = set(base_frames.keys()) | set(target_frames.keys())
    rows: list[tuple[int, float, int, float, int, float, str]] = []
    for frame in all_frames:
        if filter_cache_only and not CACHE_FRAME_REGEX.search(frame):
            continue
        b = base_frames.get(frame, 0)
        t = target_frames.get(frame, 0)
        d = t - b
        bp = (b / base_total * 100.0) if base_total > 0 else 0.0
        tp = (t / target_total * 100.0) if target_total > 0 else 0.0
        dp = tp - bp
        rows.append((d, dp, b, bp, t, tp, frame))

    if filter_cache_only:
        rows.sort(key=lambda r: (abs(r[0]), r[4]), reverse=True)
    else:
        rows.sort(key=lambda r: (r[0], r[4]), reverse=True)

    out = [
        "| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    selected = rows[:limit]
    if not selected:
        out.append("| _(no matching frames)_ | 0 (0.00%) | 0 (0.00%) | 0 | 0.00 |")
        return out
    for d, dp, b, bp, t, tp, frame in selected:
        sign = "+" if d >= 0 else ""
        psign = "+" if dp >= 0 else ""
        out.append(
            f"| `{short_frame(frame)}` | {b:,} ({bp:.2f}%) | {t:,} ({tp:.2f}%) | "
            f"{sign}{d:,} | {psign}{dp:.2f} |"
        )
    return out


def build_flamegraph_diff_md(
    profiler_mode: dict[str, str],
    collapsed_data: dict[str, dict[str, tuple[dict[str, int], dict[str, int], int]]],
) -> str:
    lines: list[str] = []
    lines.append("# Flamegraph & Sample Delta Report (`flamegraph_diff.md`)")
    lines.append("")
    lines.append(f"- Active CPU profiler event: `{profiler_mode.get('event', 'unknown')}` (`{profiler_mode.get('reason', 'n/a')}`)")
    lines.append(f"- Allocation interval: `{profiler_mode.get('alloc', 'unknown')}`")
    lines.append(f"- Differential flamegraph generator: `{profiler_mode.get('diff_generator', 'unknown')}`")
    lines.append("")

    lines.append("## Generated Flamegraph Links")
    lines.append("")
    lines.append("| Scenario | CPU HTML | CPU Collapsed | Alloc HTML | Alloc Collapsed |")
    lines.append("| --- | --- | --- | --- | --- |")
    for s in SCENARIOS:
        lines.append(
            f"| `{s}` | [cpu.html](raw/{s}/cpu.html) | [cpu.collapsed](raw/{s}/cpu.collapsed) | "
            f"[alloc.html](raw/{s}/alloc.html) | [alloc.collapsed](raw/{s}/alloc.collapsed) |"
        )
    lines.append("")
    lines.append("### Differential Flamegraphs (target vs `uncached`)")
    lines.append("")
    lines.append("| Profile | Comparison | HTML Link |")
    lines.append("| --- | --- | --- |")
    for kind, base, target, filename in DIFF_SPECS:
        lines.append(f"| `{kind}` | `{target}` vs `{base}` | [{filename}](raw/{filename}) |")
    lines.append("")

    lines.append("## Sample Totals (from `.collapsed`)")
    lines.append("")
    lines.append("| Scenario | CPU Total Samples | Alloc Total Samples |")
    lines.append("| --- | ---: | ---: |")
    for s in SCENARIOS:
        cpu_tot = collapsed_data[s]["cpu"][2]
        alloc_tot = collapsed_data[s]["alloc"][2]
        lines.append(f"| `{s}` | {cpu_tot:,} | {alloc_tot:,} |")
    lines.append("")

    for kind in ("cpu", "alloc"):
        title = "CPU" if kind == "cpu" else "Allocation"
        _, base_frames, base_total = collapsed_data["uncached"][kind]
        for target in ("cached_ram", "cached_evict"):
            _, target_frames, target_total = collapsed_data[target][kind]
            lines.append(f"## {title} Top Increased Frames: `{target}` vs `uncached`")
            lines.append("")
            lines.extend(build_frame_delta_table(base_frames, target_frames, base_total, target_total, filter_cache_only=False, limit=15))
            lines.append("")
            lines.append(f"### {title} Cache / Iterator / Serialization / GC Frames: `{target}` vs `uncached`")
            lines.append("")
            lines.extend(build_frame_delta_table(base_frames, target_frames, base_total, target_total, filter_cache_only=True, limit=20))
            lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate benchmark Markdown reports and diff flamegraphs.")
    parser.add_argument("--results-dir", default="/workspace/results", help="Path to results directory containing raw/")
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    raw_dir = results_dir / "raw"
    if not raw_dir.is_dir():
        print(f"ERROR: raw results directory does not exist: {raw_dir}", file=sys.stderr)
        return 1

    profiler_mode = parse_kv_file(raw_dir / "profiler_mode.txt")
    run_config = parse_kv_file(raw_dir / "run_config.txt")

    timings: dict[str, dict[str, Any]] = {}
    metrics: dict[str, dict[str, Any]] = {}
    outputs: dict[str, dict[str, Any]] = {}
    gc_stats: dict[str, dict[str, Any]] = {}
    collapsed_data: dict[str, dict[str, tuple[dict[str, int], dict[str, int], int]]] = {}

    for s in SCENARIOS:
        sdir = raw_dir / s
        timings[s] = load_json(sdir / "timings.json")
        metrics[s] = load_json(sdir / "spark_metrics.json")
        outputs[s] = load_json(sdir / "outputs.json")
        gc_stats[s] = parse_gc_log(sdir / "gc.log")
        collapsed_data[s] = {
            "cpu": parse_collapsed(sdir / "cpu.collapsed"),
            "alloc": parse_collapsed(sdir / "alloc.collapsed"),
        }

    # Always rebuild differential HTML flamegraphs from the current .collapsed stacks
    for kind, base, target, filename in DIFF_SPECS:
        out_path = raw_dir / filename
        base_stacks, _, base_total = collapsed_data[base][kind]
        target_stacks, _, target_total = collapsed_data[target][kind]
        generate_diff_flamegraph_html(
            out_path=out_path,
            title=f"Differential {kind.upper()} Flamegraph: {target} vs {base}",
            base_label=base,
            target_label=target,
            base_stacks=base_stacks,
            target_stacks=target_stacks,
            base_total=base_total,
            target_total=target_total,
        )

    equiv_ok, equiv_issues = verify_outputs(outputs)
    spill_violations = check_disk_spill(metrics)
    kernel_samples = {s: count_kernel_samples(collapsed_data[s]["cpu"][0]) for s in SCENARIOS}

    summary_md = build_summary_md(
        results_dir=results_dir,
        profiler_mode=profiler_mode,
        run_config=run_config,
        timings=timings,
        metrics=metrics,
        gc_stats=gc_stats,
        kernel_samples=kernel_samples,
        equiv_ok=equiv_ok,
        equiv_issues=equiv_issues,
        spill_violations=spill_violations,
    )
    (results_dir / "summary.md").write_text(summary_md, encoding="utf-8")

    explain_diff_md = build_explain_diff_md(raw_dir, timings=timings)
    (results_dir / "explain_diff.md").write_text(explain_diff_md, encoding="utf-8")

    flamegraph_diff_md = build_flamegraph_diff_md(profiler_mode, collapsed_data)
    (results_dir / "flamegraph_diff.md").write_text(flamegraph_diff_md, encoding="utf-8")

    print(f"Reports written to {results_dir}/summary.md, explain_diff.md, flamegraph_diff.md")
    failed = False
    if not equiv_ok:
        print(f"ERROR: Output equivalence check FAILED ({len(equiv_issues)} issue(s)) — see summary.md", file=sys.stderr)
        failed = True
    if spill_violations:
        print(f"ERROR: Zero disk spill invariant FAILED ({len(spill_violations)} violation(s)) — see summary.md", file=sys.stderr)
        failed = True
    if failed:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
