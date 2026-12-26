# memory.md

Agent-focused reference for `cache_spark_fail`. Keep concise and factual; measured numbers live in `results/summary.md` (do not hardcode or fabricate numbers here before a run).

## Project Goal

Minimal Dockerized Java Apache Spark (`3.5.4`, Java `17`, `local[4]`) reproducer demonstrating how a naive `out_degree > 1` auto-cache heuristic on an early wide fan-out parent node slows down downstream selective queries ("Caching makes things slow").

The DAG has 1 wide parent (`raw_events`) fanning out to 3 selective children:
- `clicks_by_region` (`event_type = 'click'`)
- `revenue_by_region` (`event_type = 'purchase'`)
- `refunds_by_user` (`event_type = 'refund'`)

When `autoCache` is enabled and `children.size() > 1`, the parent is persisted lazily with `MEMORY_ONLY`, breaking Parquet predicate pushdown / column pruning and forcing wide deserialization, serialization, memory pressure, and GC overhead.

## Strict Invariants

- **`MEMORY_ONLY` everywhere**: `cached_spill` is intentionally omitted to match production policy and avoid SSD wear. `CacheBenchmarkApp` / `DagNode` must reject any storage level other than `NONE` or `MEMORY_ONLY`. Every scenario must report `diskBytesSpilled == 0` and `diskSize == 0`.
- **Workspace-only boundary**: only read/write inside `/home/nichyjt/1_General/1_Code/6_java/cache_spark_fail`.
- **Raw + Markdown outputs only**: no essay prose in the repo, no PNG charts.
- **No cheating**: all 3 scenarios run identical logical queries on the exact same Parquet dataset in fresh JVMs, with no artificial sleeps or hardcoded metrics.

## Scenario Matrix

| Scenario | `--auto-cache` | `--storage-level` | `-Xmx` | `spark.memory.fraction` | `spark.memory.storageFraction` | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `uncached` | `false` | `NONE` | `$EVICT_XMX` (`1280m`) | `0.30` | `0.30` | Baseline with Parquet filter pushdown & column pruning (apples-to-apples heap/memory fractions with `cached_evict`) |
| `cached_ram` | `true` | `MEMORY_ONLY` | `$RAM_XMX` (`4g`) | Spark default | Spark default | Naive auto-cache when parent fits in heap |
| `cached_evict` | `true` | `MEMORY_ONLY` | `$EVICT_XMX` (`1280m`) | `0.30` | `0.30` | Naive auto-cache under memory pressure (partial cache / failed unroll + repeated recompute + GC, zero disk spill) |

Each scenario runs in a fresh JVM with `-Xlog:gc*,gc+heap=info:file=$SCENARIO_DIR/gc.log:time,uptime,level,tags` and `async-profiler` attached.

## Profiler Mode

- `async-profiler` `4.2` is installed at `/opt/async-profiler` (`lib/libasyncProfiler.so`, native `bin/jfrconv` verified at build time; no `converter.jar` fallback).
- `scripts/run_benchmarks.sh` probes `event=cpu` (`perf_events`) at startup:
  - Uses `event=cpu` if `perf_event_open` succeeds.
  - Otherwise falls back automatically to `event=ctimer` (per-thread POSIX CPU timer).
- Captures CPU and allocation (`alloc=512k`) together in a single JFR recording (`profile.jfr`), converts via `bin/jfrconv` to `cpu.html`, `cpu.collapsed`, `alloc.html`, and `alloc.collapsed`, and generates the 4 differential HTML flamegraphs (`cached_ram` vs `uncached`, `cached_evict` vs `uncached`) via `scripts/generate_report.py` from the real `.collapsed` stacks (with `$$Lambda$<id>.0xHEX` frames normalized to `$$Lambda$*` so anonymous lambdas align across JVM runs).
- Active mode (and fallback reason, if any) is written to `results/raw/profiler_mode.txt`.
- **Kernel vs user-space note**: the main issues are expected to be user-space JVM/Spark/GC (not kernel-level syscalls). If test signals later show a need to read kernel-level syscalls, revisit that discussion after running the tests.

## Architecture & File Map

```text
.
├── Dockerfile                          # maven:3.9.9-eclipse-temurin-17 + python3 + async-profiler 4.2
├── pom.xml                             # Java 17, spark-sql_2.13:3.5.4, copy-dependencies -> target/lib
├── src/main/java/com/example/sparkcache/
│   ├── DataGenerator.java              # Deterministic wide Parquet generator (16 MB row groups, sorted by event_type)
│   ├── DagNode.java                    # Minimal DAG node implementing naive out_degree > 1 auto-cache
│   ├── MetricsSparkListener.java       # Stage/task/spill/storage/block-eviction SparkListener -> spark_metrics.json
│   └── CacheBenchmarkApp.java          # CLI entrypoint (--mode=generate|run), 3-child DAG, JSON/explain output
├── scripts/
│   ├── run_benchmarks.sh               # Dataset gen, profiler auto-detect, 3-JVM run, jfrconv, report trigger
│   └── generate_report.py              # Pure stdlib parser -> summary.md, explain_diff.md, flamegraph_diff.md
├── data/                               # Generated Parquet dataset (volume-mounted; default events.parquet)
├── results/                            # Generated reports & raw artifacts (volume-mounted)
│   ├── summary.md
│   ├── explain_diff.md
│   ├── flamegraph_diff.md
│   └── raw/
│       ├── profiler_mode.txt
│       └── <scenario>/                 # timings.json, spark_metrics.json, outputs.json, gc.log,
│                                       # explain_<child>.txt, profile.jfr, cpu/alloc .html & .collapsed
├── README.md                           # User-facing quickstart & artifact inspection guide
└── memory.md                           # This file
```

## Dataset Calibration Notes

- Default shape: `600_000` rows × `50` columns (`NUM_ROWS=600000`, `NUM_COLS=50`), written across `16` partitions (for `numRows >= 200_000`).
- Schema:
  - Core (6 cols): `event_id` (long), `event_type` (string: 95% `impression`, 2% `click`, 2% `purchase`, 1% `refund`), `user_id` (long), `region` (string, 10 values), `amount` (double), `event_ts` (long).
  - Wide payload (`numCols - 6` cols): `payload_00`..`payload_43` deterministic `16`-char MD5 substring strings (`substring(md5(concat_ws(":", id, i)), 1, 16)`) that resist RLE collapse so in-memory size and serialization cost are realistic.
- Storage layout: `parquet.block.size=16777216` (16 MB row groups), range-repartitioned and sorted within partitions by `(event_type, event_id)` so Parquet min/max statistics allow `uncached` to prune most row groups for rare event types.
- Calibration notes (actual full 3-scenario numbers live in `results/summary.md` after execution):
  - Raw payload + core: ~744 B/row (~446 MB raw; ~390–440 MB Snappy Parquet across 16 files).
  - Live Parquet read bin-packs the 16 files into `5` Spark partitions; `InMemoryRelation` (`DefaultCachedBatchSerializer`) totals `~516.3 MiB` across those 5 blocks.
  - `cached_ram` (`-Xmx4g`, ~2278 MB unified / ~1139 MB immune storage): fits all 5 partitions (`~516.3 MiB`) in RAM with 0 evictions.
  - `cached_evict` (`-Xmx1280m`, `spark.memory.fraction=0.30`, `spark.memory.storageFraction=0.30`): gives ~980 MiB usable working heap (avoiding the `-Xmx512m` `OutOfMemoryError` in `DictionaryEncoding$Encoder.gatherCompressibilityStats` when 4 concurrent tasks unroll 4 partitions simultaneously) and `~294 MiB` `MemoryStore` capacity vs `~516.3 MiB` cached parent. In the live run, `3/5` blocks (`262.41 MiB`) stayed cached while `2/5` blocks (`rdd_6_2`/`rdd_6_3`) failed unroll and were never inserted (`rddBlockCacheAdds=3`, `rddBlockEvictionsOrDrops=0`), causing repeated full recomputation and re-serialization across all 3 children without OOM.
- Calibration knobs:
  - `NUM_ROWS` / `NUM_COLS`: adjust dataset size and memory footprint. Once `data/events.parquet` exists, subsequent `docker run` invocations reuse it automatically unless `FORCE_REGEN=1` is set.
  - `EVICT_XMX`: heap for `uncached` and `cached_evict` (apples-to-apples comparison; tune pressure on `cached_evict` so it triggers `MemoryStore` pressure — failed unroll / partial caching or eviction — recomputation, and GC pauses without OOMing).
  - `RAM_XMX`: heap for `cached_ram`.
  - Downstream queries in `CacheBenchmarkApp` select only columns they actually aggregate (`region`, `region+amount`, `user_id`) — no dead `payload_*` selects that Catalyst would prune away.

## Measured Results

Do not record benchmark numbers here before execution. Inspect:
- `results/summary.md` — side-by-side timing, GC, heap, spill, input, cache, and equivalence table
- `results/explain_diff.md` — unified physical plan diffs (`PushedFilters` / `ReadSchema` vs `InMemoryTableScan` / `InMemoryRelation`)
- `results/flamegraph_diff.md` — CPU/alloc frame deltas and links to HTML flamegraphs
