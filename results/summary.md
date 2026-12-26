# Spark Auto-Cache Benchmark Summary

## Run Metadata & Invariant Checks

| Field | Value |
| --- | --- |
| Profiler CPU event | `cpu` |
| Profiler alloc interval | `512k` |
| Profiler mode note | perf_events probe succeeded |
| Kernel `[k]` CPU samples (uncached / cached_ram / cached_evict) | 0 / 0 / 0 |
| JFR converter | `jfrconv` |
| Diff flamegraph generator | `generate_report.py (from .collapsed stacks)` |
| Dataset | `600000` rows x `50` cols (`/workspace/data/events.parquet`) |
| Heap config | `RAM_XMX=4g`, `EVICT_XMX=1280m` |
| Spark master | `local[4]` |
| Java | `openjdk version "17.0.15" 2025-04-15` |
| Output equivalence (all 3 scenarios) | **PASS** |
| Zero disk spill invariant (`MEMORY_ONLY`) | **PASS** |

## Scenario Comparison

| Metric | `uncached` | `cached_ram` | `cached_evict` |
| --- | ---: | ---: | ---: |
| autoCache / storageLevel | `False` / `NONE` | `True` / `MEMORY_ONLY` | `True` / `MEMORY_ONLY` |
| JVM `-Xmx` (maxMemory) | 1280 MiB | 4096 MiB | 1280 MiB |
| `spark.memory.fraction` / `storageFraction` | 0.30 / 0.30 | 0.6 / 0.5 | 0.30 / 0.30 |
| Total Wall Time (ms / s) | 3093.7 ms (3.09 s) | 7321.7 ms (7.32 s) | 17872.9 ms (17.87 s) |
| Slowdown vs `uncached` | 1.00x | 2.37x | 5.78x |
| Child: `clicks_by_region` (ms) | 1310.5 | 5540.1 | 9435.2 |
| Child: `revenue_by_region` (ms) | 277.5 | 186.1 | 3679.8 |
| Child: `refunds_by_user` (ms) | 344.1 | 232.4 | 3344.6 |
| Spark Executor Run Time (ms) | 1,617 | 17,326 | 46,963 |
| Spark Executor CPU Time (ms) | 886.4 | 13388.6 | 32056.5 |
| Spark Task GC Time (ms) | 111 | 2,796 | 12,887 |
| `gc.log` STW Pause Count (Y / F / O) | 76 (34 / 0 / 42) | 65 (47 / 0 / 18) | 535 (409 / 0 / 126) |
| `gc.log` Total Pause (ms) | 147.9 | 778.0 | 4310.0 |
| `gc.log` Max Pause (ms) | 6.7 | 42.5 | 32.6 |
| `gc.log` GC % of Wall Time | 4.78% | 10.63% | 24.11% |
| Peak Heap Used (MiB / % of maxMem) | 209.0 MiB (16.3%) | 2953.0 MiB (72.1%) | 1116.0 MiB (87.2%) |
| `gc.log` Max Heap Capacity (MiB) | 742.0 | 3968.0 | 1280.0 |
| Memory Bytes Spilled | 0 B | 0 B | 0 B |
| **Disk Bytes Spilled** | **0 B** | **0 B** | **0 B** |
| Input Bytes Read (Parquet + Cache) | 2.39 MiB | 1.95 GiB | 1.70 GiB |
| Input Records Read | 69,378 | 600,411 | 1,800,350 |
| Shuffle Read / Write Bytes | 119.95 KiB / 76.70 KiB | 119.99 KiB / 76.73 KiB | 119.99 KiB / 76.73 KiB |
| Cached Partitions (max / final) | 0 / 0 | 5 / 5 | 2 / 2 |
| Max Live RDD Mem | 0 B | 516.38 MiB | 131.37 MiB |
| Final RDD Disk Size | 0 B | 0 B | 0 B |
| RDD Block Cache Adds | 0 | 5 | 2 |
| RDD Block Evictions / Drops | 0 | 0 | 0 |
| RDD Block Disk Spills | 0 | 0 | 0 |

> Note: Spark's `TaskMetrics.inputMetrics.bytesRead` sums both Parquet scan bytes and `InMemoryTableScan` `BlockManager` cached-batch reads, so `cached_ram` can show higher total `Input Bytes Read` than `cached_evict` even when `cached_evict` re-scans more Parquet records (see Per-Stage Summary below).

## Per-Child Timing Breakdown

| Child Query | `uncached` (ms) | `cached_ram` (ms) | `cached_ram / uncached` | `cached_evict` (ms) | `cached_evict / uncached` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `clicks_by_region` | 1310.5 | 5540.1 | 4.23x | 9435.2 | 7.20x |
| `revenue_by_region` | 277.5 | 186.1 | 0.67x | 3679.8 | 13.26x |
| `refunds_by_user` | 344.1 | 232.4 | 0.68x | 3344.6 | 9.72x |

## Per-Child RDD Storage Snapshots

| Scenario | After Child | Cached / Total Partitions | Mem Size | Disk Size | Driver Remaining / Max Mem |
| --- | --- | ---: | ---: | ---: | ---: |
| `uncached` | `clicks_by_region` | 0 / 0 | 0 B | 0 B | 293.95 MiB / 294.00 MiB |
| `uncached` | `revenue_by_region` | 0 / 0 | 0 B | 0 B | 293.95 MiB / 294.00 MiB |
| `uncached` | `refunds_by_user` | 0 / 0 | 0 B | 0 B | 293.95 MiB / 294.00 MiB |
| `cached_ram` | `clicks_by_region` | 5 / 5 | 516.38 MiB | 0 B | 1.72 GiB / 2.22 GiB |
| `cached_ram` | `revenue_by_region` | 5 / 5 | 516.38 MiB | 0 B | 1.72 GiB / 2.22 GiB |
| `cached_ram` | `refunds_by_user` | 5 / 5 | 516.38 MiB | 0 B | 1.72 GiB / 2.22 GiB |
| `cached_evict` | `clicks_by_region` | 2 / 5 | 131.37 MiB | 0 B | 162.58 MiB / 294.00 MiB |
| `cached_evict` | `revenue_by_region` | 2 / 5 | 131.37 MiB | 0 B | 162.50 MiB / 294.00 MiB |
| `cached_evict` | `refunds_by_user` | 2 / 5 | 131.37 MiB | 0 B | 162.50 MiB / 294.00 MiB |

## Per-Stage Summary

| Scenario | Stage | Tasks | Run (ms) | CPU (ms) | Task GC (ms) | Input Bytes | Input Rows | Mem Spill | Disk Spill |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `uncached` | 0 | 1 | 114 | 23.5 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 1 | 5 | 812 | 477.6 | 48 | 715.81 KiB | 17,953 | 0 B | 0 B |
| `uncached` | 3 | 1 | 32 | 32.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 5 | 1 | 8 | 8.1 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 8 | 1 | 24 | 24.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 9 | 5 | 225 | 129.9 | 22 | 1.01 MiB | 34,656 | 0 B | 0 B |
| `uncached` | 11 | 1 | 14 | 10.8 | 2 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 13 | 1 | 8 | 6.0 | 2 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 16 | 1 | 4 | 3.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 17 | 5 | 307 | 108.7 | 31 | 702.98 KiB | 16,769 | 0 B | 0 B |
| `uncached` | 19 | 1 | 25 | 21.9 | 2 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 21 | 1 | 16 | 16.5 | 2 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 24 | 1 | 28 | 23.4 | 2 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 0 | 1 | 124 | 25.5 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 1 | 5 | 16,350 | 12912.9 | 2,764 | 443.06 MiB | 600,000 | 0 B | 0 B |
| `cached_ram` | 2 | 5 | 488 | 209.3 | 32 | 516.38 MiB | 137 | 0 B | 0 B |
| `cached_ram` | 4 | 1 | 31 | 30.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 6 | 1 | 6 | 6.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 9 | 1 | 18 | 18.4 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 10 | 5 | 112 | 56.8 | 0 | 516.38 MiB | 137 | 0 B | 0 B |
| `cached_ram` | 12 | 1 | 8 | 8.1 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 14 | 1 | 5 | 5.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 17 | 1 | 2 | 2.4 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 18 | 5 | 127 | 56.5 | 0 | 516.38 MiB | 137 | 0 B | 0 B |
| `cached_ram` | 20 | 1 | 16 | 16.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 22 | 1 | 14 | 14.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 25 | 1 | 25 | 25.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 0 | 1 | 120 | 24.4 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 1 | 5 | 15,962 | 10600.2 | 4,282 | 359.88 MiB | 458,150 | 0 B | 0 B |
| `cached_evict` | 2 | 5 | 10,772 | 7547.4 | 2,847 | 461.75 MiB | 447,400 | 0 B | 0 B |
| `cached_evict` | 4 | 1 | 29 | 29.5 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 6 | 1 | 6 | 6.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 9 | 1 | 18 | 18.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 10 | 5 | 10,540 | 7254.2 | 2,989 | 461.75 MiB | 447,400 | 0 B | 0 B |
| `cached_evict` | 12 | 1 | 8 | 8.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 14 | 1 | 4 | 4.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 17 | 1 | 3 | 3.2 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 18 | 5 | 9,456 | 6514.4 | 2,769 | 461.75 MiB | 447,400 | 0 B | 0 B |
| `cached_evict` | 20 | 1 | 14 | 14.8 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 22 | 1 | 11 | 11.4 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 25 | 1 | 20 | 20.1 | 0 | 0 B | 0 | 0 B | 0 B |

## Related Reports

- Physical plan diffs: [explain_diff.md](explain_diff.md)
- Flamegraphs & CPU/Alloc delta tables: [flamegraph_diff.md](flamegraph_diff.md)
