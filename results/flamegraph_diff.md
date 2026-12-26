# Flamegraph & Sample Delta Report (`flamegraph_diff.md`)

- Active CPU profiler event: `cpu` (`perf_events probe succeeded`)
- Allocation interval: `512k`
- Differential flamegraph generator: `generate_report.py (from .collapsed stacks)`

## Generated Flamegraph Links

| Scenario | CPU HTML | CPU Collapsed | Alloc HTML | Alloc Collapsed |
| --- | --- | --- | --- | --- |
| `uncached` | [cpu.html](raw/uncached/cpu.html) | [cpu.collapsed](raw/uncached/cpu.collapsed) | [alloc.html](raw/uncached/alloc.html) | [alloc.collapsed](raw/uncached/alloc.collapsed) |
| `cached_ram` | [cpu.html](raw/cached_ram/cpu.html) | [cpu.collapsed](raw/cached_ram/cpu.collapsed) | [alloc.html](raw/cached_ram/alloc.html) | [alloc.collapsed](raw/cached_ram/alloc.collapsed) |
| `cached_evict` | [cpu.html](raw/cached_evict/cpu.html) | [cpu.collapsed](raw/cached_evict/cpu.collapsed) | [alloc.html](raw/cached_evict/alloc.html) | [alloc.collapsed](raw/cached_evict/alloc.collapsed) |

### Differential Flamegraphs (target vs `uncached`)

| Profile | Comparison | HTML Link |
| --- | --- | --- |
| `cpu` | `cached_ram` vs `uncached` | [diff_cpu_cached_ram_vs_uncached.html](raw/diff_cpu_cached_ram_vs_uncached.html) |
| `cpu` | `cached_evict` vs `uncached` | [diff_cpu_cached_evict_vs_uncached.html](raw/diff_cpu_cached_evict_vs_uncached.html) |
| `alloc` | `cached_ram` vs `uncached` | [diff_alloc_cached_ram_vs_uncached.html](raw/diff_alloc_cached_ram_vs_uncached.html) |
| `alloc` | `cached_evict` vs `uncached` | [diff_alloc_cached_evict_vs_uncached.html](raw/diff_alloc_cached_evict_vs_uncached.html) |

## Sample Totals (from `.collapsed`)

| Scenario | CPU Total Samples | Alloc Total Samples |
| --- | ---: | ---: |
| `uncached` | 1,659 | 1,586 |
| `cached_ram` | 4,502 | 26,581 |
| `cached_evict` | 11,147 | 77,552 |

## CPU Top Increased Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `/usr/lib/x86_64-linux-gnu/libc.so.6` | 1,257 (75.77%) | 2,864 (63.62%) | +1,607 | -12.15 |
| `clone` | 1,238 (74.62%) | 2,793 (62.04%) | +1,555 | -12.58 |
| `Thread::call_run` | 1,238 (74.62%) | 2,793 (62.04%) | +1,555 | -12.58 |
| `thread_native_entry` | 1,238 (74.62%) | 2,793 (62.04%) | +1,555 | -12.58 |
| `org/apache/spark/rdd/RDD.iterator_[0]` | 20 (1.21%) | 1,313 (29.16%) | +1,293 | +27.96 |
| `org/apache/spark/scheduler/ResultTask.runTask_[0]` | 15 (0.90%) | 1,308 (29.05%) | +1,293 | +28.15 |
| `org/apache/spark/rdd/RDD.getOrCompute_[0]` | 0 (0.00%) | 1,291 (28.68%) | +1,291 | +28.68 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[0]` | 0 (0.00%) | 1,291 (28.68%) | +1,291 | +28.68 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[0]` | 0 (0.00%) | 1,291 (28.68%) | +1,291 | +28.68 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[0]` | 2 (0.12%) | 1,291 (28.68%) | +1,289 | +28.56 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[0]` | 2 (0.12%) | 1,291 (28.68%) | +1,289 | +28.56 |
| `org/apache/spark/storage/BlockManager$$Lambda$*.apply_[0]` | 2 (0.12%) | 1,290 (28.65%) | +1,288 | +28.53 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[0]` | 2 (0.12%) | 1,290 (28.65%) | +1,288 | +28.53 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[0]` | 2 (0.12%) | 1,286 (28.57%) | +1,284 | +28.44 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[0]` | 2 (0.12%) | 1,285 (28.54%) | +1,283 | +28.42 |

### CPU Cache / Iterator / Serialization / GC Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[0]` | 0 (0.00%) | 1,291 (28.68%) | +1,291 | +28.68 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[0]` | 0 (0.00%) | 1,291 (28.68%) | +1,291 | +28.68 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[0]` | 2 (0.12%) | 1,291 (28.68%) | +1,289 | +28.56 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[0]` | 2 (0.12%) | 1,291 (28.68%) | +1,289 | +28.56 |
| `org/apache/spark/storage/BlockManager$$Lambda$*.apply_[0]` | 2 (0.12%) | 1,290 (28.65%) | +1,288 | +28.53 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[0]` | 2 (0.12%) | 1,290 (28.65%) | +1,288 | +28.53 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[0]` | 2 (0.12%) | 1,286 (28.57%) | +1,284 | +28.44 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[0]` | 2 (0.12%) | 1,285 (28.54%) | +1,283 | +28.42 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[0]` | 0 (0.00%) | 1,220 (27.10%) | +1,220 | +27.10 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[0]` | 0 (0.00%) | 1,219 (27.08%) | +1,219 | +27.08 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 1,219 (27.08%) | +1,219 | +27.08 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 850 (18.88%) | +850 | +18.88 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[i]` | 0 (0.00%) | 847 (18.81%) | +847 | +18.81 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[i]` | 0 (0.00%) | 847 (18.81%) | +847 | +18.81 |
| `G1EvacuateRegionsBaseTask::work` | 23 (1.39%) | 850 (18.88%) | +827 | +17.49 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[i]` | 0 (0.00%) | 758 (16.84%) | +758 | +16.84 |
| `.../execution/columnar/compression/CompressibleColumnBuilder$$Lambda$*.apply_[i]` | 0 (0.00%) | 748 (16.61%) | +748 | +16.61 |
| `...mpression/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1_[i]` | 0 (0.00%) | 737 (16.37%) | +737 | +16.37 |
| `...n/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1$adapted_[i]` | 0 (0.00%) | 737 (16.37%) | +737 | +16.37 |
| `G1ParScanThreadState::trim_queue_to_threshold` | 9 (0.54%) | 710 (15.77%) | +701 | +15.23 |

## CPU Top Increased Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `/usr/lib/x86_64-linux-gnu/libc.so.6` | 1,257 (75.77%) | 7,661 (68.73%) | +6,404 | -7.04 |
| `clone` | 1,238 (74.62%) | 7,566 (67.87%) | +6,328 | -6.75 |
| `Thread::call_run` | 1,238 (74.62%) | 7,566 (67.87%) | +6,328 | -6.75 |
| `thread_native_entry` | 1,238 (74.62%) | 7,566 (67.87%) | +6,328 | -6.75 |
| `GangWorker::loop` | 134 (8.08%) | 5,468 (49.05%) | +5,334 | +40.98 |
| `GangWorker::run` | 134 (8.08%) | 5,468 (49.05%) | +5,334 | +40.98 |
| `G1EvacuateRegionsBaseTask::work` | 23 (1.39%) | 4,482 (40.21%) | +4,459 | +38.82 |
| `G1EvacuateRegionsTask::scan_roots` | 18 (1.08%) | 3,759 (33.72%) | +3,741 | +32.64 |
| `G1RemSet::scan_heap_roots` | 10 (0.60%) | 3,717 (33.35%) | +3,707 | +32.74 |
| `G1ScanHRForRegionClosure::scan_heap_roots` | 10 (0.60%) | 3,713 (33.31%) | +3,703 | +32.71 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally$_[0]` | 94 (5.67%) | 3,214 (28.83%) | +3,120 | +23.17 |
| `org/apache/spark/util/Utils$.tryWithSafeFinally_[0]` | 94 (5.67%) | 3,214 (28.83%) | +3,120 | +23.17 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally_[0]` | 94 (5.67%) | 3,214 (28.83%) | +3,120 | +23.17 |
| `org/apache/spark/scheduler/Task.run_[0]` | 90 (5.42%) | 3,210 (28.80%) | +3,120 | +23.37 |
| `org/apache/spark/executor/Executor$TaskRunner$$Lambda$*.apply_[0]` | 90 (5.42%) | 3,210 (28.80%) | +3,120 | +23.37 |

### CPU Cache / Iterator / Serialization / GC Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `G1EvacuateRegionsBaseTask::work` | 23 (1.39%) | 4,482 (40.21%) | +4,459 | +38.82 |
| `G1EvacuateRegionsTask::scan_roots` | 18 (1.08%) | 3,759 (33.72%) | +3,741 | +32.64 |
| `G1RemSet::scan_heap_roots` | 10 (0.60%) | 3,717 (33.35%) | +3,707 | +32.74 |
| `G1ScanHRForRegionClosure::scan_heap_roots` | 10 (0.60%) | 3,713 (33.31%) | +3,703 | +32.71 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 3,061 (27.46%) | +3,061 | +27.46 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[0]` | 0 (0.00%) | 3,059 (27.44%) | +3,059 | +27.44 |
| `G1ParScanThreadState::trim_queue_to_threshold` | 9 (0.54%) | 2,826 (25.35%) | +2,817 | +24.81 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[0]` | 2 (0.12%) | 2,524 (22.64%) | +2,522 | +22.52 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[0]` | 2 (0.12%) | 2,523 (22.63%) | +2,521 | +22.51 |
| `org/apache/spark/storage/BlockManager$$Lambda$*.apply_[0]` | 2 (0.12%) | 2,523 (22.63%) | +2,521 | +22.51 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[0]` | 2 (0.12%) | 2,523 (22.63%) | +2,521 | +22.51 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[0]` | 0 (0.00%) | 2,521 (22.62%) | +2,521 | +22.62 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[0]` | 0 (0.00%) | 2,521 (22.62%) | +2,521 | +22.62 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[0]` | 2 (0.12%) | 2,517 (22.58%) | +2,515 | +22.46 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[0]` | 2 (0.12%) | 2,517 (22.58%) | +2,515 | +22.46 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[0]` | 0 (0.00%) | 2,424 (21.75%) | +2,424 | +21.75 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[i]` | 0 (0.00%) | 2,104 (18.88%) | +2,104 | +18.88 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[i]` | 0 (0.00%) | 2,102 (18.86%) | +2,102 | +18.86 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[i]` | 0 (0.00%) | 2,102 (18.86%) | +2,102 | +18.86 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[i]` | 0 (0.00%) | 1,841 (16.52%) | +1,841 | +16.52 |

## Allocation Top Increased Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/rdd/RDD.iterator_[j]` | 76 (4.79%) | 25,254 (95.01%) | +25,178 | +90.22 |
| `org/apache/spark/scheduler/ResultTask.runTask_[j]` | 59 (3.72%) | 25,236 (94.94%) | +25,177 | +91.22 |
| `org/apache/spark/storage/BlockManager$$Lambda$*.apply_[j]` | 1 (0.06%) | 25,168 (94.68%) | +25,167 | +94.62 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 25,168 (94.68%) | +25,166 | +94.56 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[j]` | 2 (0.13%) | 25,167 (94.68%) | +25,165 | +94.55 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[j]` | 1 (0.06%) | 25,166 (94.68%) | +25,165 | +94.61 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[j]` | 0 (0.00%) | 25,163 (94.67%) | +25,163 | +94.67 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[j]` | 0 (0.00%) | 25,163 (94.67%) | +25,163 | +94.67 |
| `org/apache/spark/rdd/RDD.getOrCompute_[j]` | 0 (0.00%) | 25,163 (94.67%) | +25,163 | +94.67 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[j]` | 1 (0.06%) | 25,148 (94.61%) | +25,147 | +94.55 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[j]` | 0 (0.00%) | 25,147 (94.61%) | +25,147 | +94.61 |
| `org/apache/spark/executor/Executor$TaskRunner.run_[j]` | 434 (27.36%) | 25,429 (95.67%) | +24,995 | +68.30 |
| `org/apache/spark/util/Utils$.tryWithSafeFinally_[j]` | 437 (27.55%) | 25,429 (95.67%) | +24,992 | +68.11 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally_[j]` | 437 (27.55%) | 25,429 (95.67%) | +24,992 | +68.11 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally$_[j]` | 437 (27.55%) | 25,429 (95.67%) | +24,992 | +68.11 |

### Allocation Cache / Iterator / Serialization / GC Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/storage/BlockManager$$Lambda$*.apply_[j]` | 1 (0.06%) | 25,168 (94.68%) | +25,167 | +94.62 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 25,168 (94.68%) | +25,166 | +94.56 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[j]` | 2 (0.13%) | 25,167 (94.68%) | +25,165 | +94.55 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[j]` | 1 (0.06%) | 25,166 (94.68%) | +25,165 | +94.61 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[j]` | 0 (0.00%) | 25,163 (94.67%) | +25,163 | +94.67 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[j]` | 0 (0.00%) | 25,163 (94.67%) | +25,163 | +94.67 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[j]` | 1 (0.06%) | 25,148 (94.61%) | +25,147 | +94.55 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[j]` | 0 (0.00%) | 25,147 (94.61%) | +25,147 | +94.61 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[j]` | 0 (0.00%) | 24,588 (92.50%) | +24,588 | +92.50 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 24,587 (92.50%) | +24,587 | +92.50 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[j]` | 0 (0.00%) | 15,650 (58.88%) | +15,650 | +58.88 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 15,650 (58.88%) | +15,650 | +58.88 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 15,650 (58.88%) | +15,650 | +58.88 |
| `.../execution/columnar/compression/CompressibleColumnBuilder$$Lambda$*.apply_[j]` | 0 (0.00%) | 14,179 (53.34%) | +14,179 | +53.34 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[j]` | 0 (0.00%) | 14,131 (53.16%) | +14,131 | +53.16 |
| `...n/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1$adapted_[j]` | 0 (0.00%) | 14,124 (53.14%) | +14,124 | +53.14 |
| `...mpression/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1_[j]` | 0 (0.00%) | 14,124 (53.14%) | +14,124 | +53.14 |
| `...l/execution/columnar/DefaultCachedBatchSerializer$$anon$1$$Lambda$*.apply_[j]` | 0 (0.00%) | 2,985 (11.23%) | +2,985 | +11.23 |
| `...l/execution/columnar/DefaultCachedBatchSerializer$$anon$1.$anonfun$next$5_[j]` | 0 (0.00%) | 1,904 (7.16%) | +1,904 | +7.16 |
| `...spark/sql/execution/columnar/compression/CompressibleColumnBuilder.build$_[j]` | 0 (0.00%) | 1,904 (7.16%) | +1,904 | +7.16 |

## Allocation Top Increased Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/executor/Executor$TaskRunner.run_[j]` | 434 (27.36%) | 76,395 (98.51%) | +75,961 | +71.14 |
| `org/apache/spark/util/Utils$.tryWithSafeFinally_[j]` | 437 (27.55%) | 76,377 (98.48%) | +75,940 | +70.93 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally_[j]` | 437 (27.55%) | 76,377 (98.48%) | +75,940 | +70.93 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally$_[j]` | 437 (27.55%) | 76,377 (98.48%) | +75,940 | +70.93 |
| `org/apache/spark/scheduler/Task.run_[j]` | 401 (25.28%) | 76,338 (98.43%) | +75,937 | +73.15 |
| `org/apache/spark/executor/Executor$TaskRunner$$Lambda$*.apply_[j]` | 401 (25.28%) | 76,338 (98.43%) | +75,937 | +73.15 |
| `org/apache/spark/executor/Executor$TaskRunner.$anonfun$run$4_[j]` | 401 (25.28%) | 76,338 (98.43%) | +75,937 | +73.15 |
| `org/apache/spark/TaskContext.runTaskWithListeners_[j]` | 399 (25.16%) | 76,333 (98.43%) | +75,934 | +73.27 |
| `java/lang/Thread.run_[j]` | 527 (33.23%) | 76,456 (98.59%) | +75,929 | +65.36 |
| `java/util/concurrent/ThreadPoolExecutor$Worker.run_[j]` | 526 (33.17%) | 76,455 (98.59%) | +75,929 | +65.42 |
| `java/util/concurrent/ThreadPoolExecutor.runWorker_[j]` | 526 (33.17%) | 76,455 (98.59%) | +75,929 | +65.42 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[j]` | 0 (0.00%) | 74,741 (96.38%) | +74,741 | +96.38 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 74,739 (96.37%) | +74,739 | +96.37 |
| `org/apache/spark/rdd/RDD.iterator_[j]` | 76 (4.79%) | 57,870 (74.62%) | +57,794 | +69.83 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 57,779 (74.50%) | +57,777 | +74.38 |

### Allocation Cache / Iterator / Serialization / GC Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[j]` | 0 (0.00%) | 74,741 (96.38%) | +74,741 | +96.38 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 74,739 (96.37%) | +74,739 | +96.37 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 57,779 (74.50%) | +57,777 | +74.38 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[j]` | 2 (0.13%) | 57,779 (74.50%) | +57,777 | +74.38 |
| `org/apache/spark/storage/BlockManager$$Lambda$*.apply_[j]` | 1 (0.06%) | 57,775 (74.50%) | +57,774 | +74.44 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[j]` | 1 (0.06%) | 57,775 (74.50%) | +57,774 | +74.44 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[j]` | 0 (0.00%) | 57,774 (74.50%) | +57,774 | +74.50 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[j]` | 0 (0.00%) | 57,774 (74.50%) | +57,774 | +74.50 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[j]` | 1 (0.06%) | 57,759 (74.48%) | +57,758 | +74.41 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[j]` | 0 (0.00%) | 57,758 (74.48%) | +57,758 | +74.48 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[j]` | 0 (0.00%) | 47,426 (61.15%) | +47,426 | +61.15 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 47,426 (61.15%) | +47,426 | +61.15 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 47,426 (61.15%) | +47,426 | +61.15 |
| `.../execution/columnar/compression/CompressibleColumnBuilder$$Lambda$*.apply_[j]` | 0 (0.00%) | 43,055 (55.52%) | +43,055 | +55.52 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[j]` | 0 (0.00%) | 42,923 (55.35%) | +42,923 | +55.35 |
| `...n/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1$adapted_[j]` | 0 (0.00%) | 42,909 (55.33%) | +42,909 | +55.33 |
| `...mpression/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1_[j]` | 0 (0.00%) | 42,909 (55.33%) | +42,909 | +55.33 |
| `...l/execution/columnar/DefaultCachedBatchSerializer$$anon$1$$Lambda$*.apply_[j]` | 0 (0.00%) | 9,306 (12.00%) | +9,306 | +12.00 |
| `...l/execution/columnar/DefaultCachedBatchSerializer$$anon$1.$anonfun$next$5_[j]` | 0 (0.00%) | 6,056 (7.81%) | +6,056 | +7.81 |
| `...spark/sql/execution/columnar/compression/CompressibleColumnBuilder.build$_[j]` | 0 (0.00%) | 6,056 (7.81%) | +6,056 | +7.81 |
