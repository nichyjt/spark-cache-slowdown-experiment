# Spark Auto-Cache Benchmark Summary

## Run Metadata & Invariant Checks

| Field | Value |
| --- | --- |
| Profiler CPU event | `cpu` |
| Profiler alloc interval | `512k` |
| Profiler mode note | perf_events probe succeeded |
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
| JVM `-Xmx` (maxMemory) | 4096 MiB | 4096 MiB | 1280 MiB |
| `spark.memory.fraction` / `storageFraction` | 0.6 / 0.5 | 0.6 / 0.5 | 0.30 / 0.30 |
| Total Wall Time (ms / s) | 3259.3 ms (3.26 s) | 6747.9 ms (6.75 s) | 16835.5 ms (16.84 s) |
| Slowdown vs `uncached` | 1.00x | 2.07x | 5.17x |
| Child: `clicks_by_region` (ms) | 1466.8 | 4944.7 | 9280.0 |
| Child: `revenue_by_region` (ms) | 288.4 | 255.5 | 3048.1 |
| Child: `refunds_by_user` (ms) | 280.3 | 232.6 | 3031.4 |
| Spark Executor Run Time (ms) | 1,649 | 16,027 | 37,647 |
| Spark Executor CPU Time (ms) | 973.9 | 12863.7 | 26953.7 |
| Spark Task GC Time (ms) | 94 | 2,188 | 9,122 |
| `gc.log` STW Pause Count (Y / F / O) | 45 (25 / 0 / 20) | 64 (44 / 0 / 20) | 452 (326 / 0 / 126) |
| `gc.log` Total Pause (ms) | 100.0 | 640.3 | 3504.0 |
| `gc.log` Max Pause (ms) | 8.5 | 41.6 | 22.2 |
| `gc.log` GC % of Wall Time | 3.07% | 9.49% | 20.81% |
| Peak Heap Used (MiB / % of maxMem) | 296.0 MiB (7.2%) | 2591.0 MiB (63.3%) | 1051.0 MiB (82.1%) |
| `gc.log` Max Heap Capacity (MiB) | 744.0 | 3658.0 | 1280.0 |
| Memory Bytes Spilled | 0 B | 0 B | 0 B |
| **Disk Bytes Spilled** | **0 B** | **0 B** | **0 B** |
| Input Bytes Read | 2.39 MiB | 1.95 GiB | 1.76 GiB |
| Input Records Read | 69,378 | 600,411 | 1,492,960 |
| Shuffle Read / Write Bytes | 119.95 KiB / 76.70 KiB | 119.99 KiB / 76.73 KiB | 119.99 KiB / 76.73 KiB |
| Cached Partitions (max / final) | 0 / 0 | 5 / 5 | 3 / 3 |
| Max Live RDD Mem | 0 B | 516.38 MiB | 262.41 MiB |
| Final RDD Disk Size | 0 B | 0 B | 0 B |
| RDD Block Cache Adds | 0 | 5 | 3 |
| RDD Block Evictions / Drops | 0 | 0 | 0 |
| RDD Block Disk Spills | 0 | 0 | 0 |

## Per-Child Timing Breakdown

| Child Query | `uncached` (ms) | `cached_ram` (ms) | `cached_ram / uncached` | `cached_evict` (ms) | `cached_evict / uncached` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `clicks_by_region` | 1466.8 | 4944.7 | 3.37x | 9280.0 | 6.33x |
| `revenue_by_region` | 288.4 | 255.5 | 0.89x | 3048.1 | 10.57x |
| `refunds_by_user` | 280.3 | 232.6 | 0.83x | 3031.4 | 10.81x |

## Per-Child RDD Storage Snapshots

| Scenario | After Child | Cached / Total Partitions | Mem Size | Disk Size | Driver Remaining / Max Mem |
| --- | --- | ---: | ---: | ---: | ---: |
| `uncached` | `clicks_by_region` | 0 / 0 | 0 B | 0 B | 2.22 GiB / 2.22 GiB |
| `uncached` | `revenue_by_region` | 0 / 0 | 0 B | 0 B | 2.22 GiB / 2.22 GiB |
| `uncached` | `refunds_by_user` | 0 / 0 | 0 B | 0 B | 2.22 GiB / 2.22 GiB |
| `cached_ram` | `clicks_by_region` | 5 / 5 | 516.38 MiB | 0 B | 1.72 GiB / 2.22 GiB |
| `cached_ram` | `revenue_by_region` | 5 / 5 | 516.38 MiB | 0 B | 1.72 GiB / 2.22 GiB |
| `cached_ram` | `refunds_by_user` | 5 / 5 | 516.38 MiB | 0 B | 1.72 GiB / 2.22 GiB |
| `cached_evict` | `clicks_by_region` | 3 / 5 | 262.41 MiB | 0 B | 31.53 MiB / 294.00 MiB |
| `cached_evict` | `revenue_by_region` | 3 / 5 | 262.41 MiB | 0 B | 31.45 MiB / 294.00 MiB |
| `cached_evict` | `refunds_by_user` | 3 / 5 | 262.41 MiB | 0 B | 31.46 MiB / 294.00 MiB |

## Per-Stage Summary

| Scenario | Stage | Tasks | Run (ms) | CPU (ms) | Task GC (ms) | Input Bytes | Input Rows | Mem Spill | Disk Spill |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `uncached` | 0 | 1 | 111 | 24.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 1 | 5 | 908 | 536.5 | 72 | 715.81 KiB | 17,953 | 0 B | 0 B |
| `uncached` | 3 | 1 | 36 | 36.6 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 5 | 1 | 8 | 8.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 8 | 1 | 27 | 26.6 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 9 | 5 | 288 | 139.4 | 22 | 1.01 MiB | 34,656 | 0 B | 0 B |
| `uncached` | 11 | 1 | 13 | 11.6 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 13 | 1 | 6 | 6.4 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 16 | 1 | 3 | 3.2 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 17 | 5 | 185 | 116.9 | 0 | 702.98 KiB | 16,769 | 0 B | 0 B |
| `uncached` | 19 | 1 | 26 | 25.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 21 | 1 | 12 | 12.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `uncached` | 24 | 1 | 26 | 26.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 0 | 1 | 123 | 25.6 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 1 | 5 | 15,115 | 12388.2 | 2,188 | 443.06 MiB | 600,000 | 0 B | 0 B |
| `cached_ram` | 2 | 5 | 398 | 197.8 | 0 | 516.38 MiB | 137 | 0 B | 0 B |
| `cached_ram` | 4 | 1 | 24 | 24.5 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 6 | 1 | 9 | 9.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 9 | 1 | 18 | 17.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 10 | 5 | 160 | 66.4 | 0 | 516.38 MiB | 137 | 0 B | 0 B |
| `cached_ram` | 12 | 1 | 12 | 12.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 14 | 1 | 5 | 5.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 17 | 1 | 2 | 2.5 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 18 | 5 | 101 | 55.0 | 0 | 516.38 MiB | 137 | 0 B | 0 B |
| `cached_ram` | 20 | 1 | 23 | 23.1 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 22 | 1 | 12 | 12.1 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_ram` | 25 | 1 | 25 | 24.4 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 0 | 1 | 128 | 27.0 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 1 | 5 | 15,633 | 10647.3 | 4,024 | 371.71 MiB | 489,489 | 0 B | 0 B |
| `cached_evict` | 2 | 5 | 10,254 | 7249.4 | 2,744 | 465.94 MiB | 413,125 | 0 B | 0 B |
| `cached_evict` | 4 | 1 | 30 | 29.3 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 6 | 1 | 5 | 5.2 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 9 | 1 | 16 | 16.6 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 10 | 5 | 5,764 | 4476.4 | 1,154 | 480.32 MiB | 295,173 | 0 B | 0 B |
| `cached_evict` | 12 | 1 | 10 | 10.2 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 14 | 1 | 4 | 4.2 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 17 | 1 | 2 | 2.7 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 18 | 5 | 5,755 | 4437.2 | 1,200 | 480.32 MiB | 295,173 | 0 B | 0 B |
| `cached_evict` | 20 | 1 | 16 | 16.9 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 22 | 1 | 10 | 10.8 | 0 | 0 B | 0 | 0 B | 0 B |
| `cached_evict` | 25 | 1 | 20 | 20.5 | 0 | 0 B | 0 | 0 B | 0 B |

## Related Reports

- Physical plan diffs: [explain_diff.md](explain_diff.md)
- Flamegraphs & CPU/Alloc delta tables: [flamegraph_diff.md](flamegraph_diff.md)
