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
| `uncached` | 1,670 | 1,535 |
| `cached_ram` | 4,171 | 26,494 |
| `cached_evict` | 9,669 | 64,519 |

## CPU Top Increased Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `/usr/lib/x86_64-linux-gnu/libc.so.6` | 1,230 (73.65%) | 2,593 (62.17%) | +1,363 | -11.49 |
| `clone` | 1,211 (72.51%) | 2,532 (60.70%) | +1,321 | -11.81 |
| `Thread::call_run` | 1,211 (72.51%) | 2,531 (60.68%) | +1,320 | -11.83 |
| `thread_native_entry` | 1,211 (72.51%) | 2,531 (60.68%) | +1,320 | -11.83 |
| `.../spark/executor/Executor$TaskRunner$$Lambda$1438.0x00007e7fa480b680.apply_[0]` | 0 (0.00%) | 1,295 (31.05%) | +1,295 | +31.05 |
| `org/apache/spark/scheduler/ResultTask.runTask_[0]` | 17 (1.02%) | 1,253 (30.04%) | +1,236 | +29.02 |
| `org/apache/spark/rdd/RDD.iterator_[0]` | 23 (1.38%) | 1,256 (30.11%) | +1,233 | +28.74 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[0]` | 0 (0.00%) | 1,233 (29.56%) | +1,233 | +29.56 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[0]` | 0 (0.00%) | 1,233 (29.56%) | +1,233 | +29.56 |
| `org/apache/spark/rdd/RDD.getOrCompute_[0]` | 0 (0.00%) | 1,233 (29.56%) | +1,233 | +29.56 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x00007e7fa47bdac8.apply_[0]` | 0 (0.00%) | 1,231 (29.51%) | +1,231 | +29.51 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[0]` | 2 (0.12%) | 1,232 (29.54%) | +1,230 | +29.42 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[0]` | 2 (0.12%) | 1,231 (29.51%) | +1,229 | +29.39 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[0]` | 2 (0.12%) | 1,231 (29.51%) | +1,229 | +29.39 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[0]` | 2 (0.12%) | 1,229 (29.47%) | +1,227 | +29.35 |

### CPU Cache / Iterator / Serialization / GC Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[0]` | 0 (0.00%) | 1,233 (29.56%) | +1,233 | +29.56 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[0]` | 0 (0.00%) | 1,233 (29.56%) | +1,233 | +29.56 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x00007e7fa47bdac8.apply_[0]` | 0 (0.00%) | 1,231 (29.51%) | +1,231 | +29.51 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[0]` | 2 (0.12%) | 1,232 (29.54%) | +1,230 | +29.42 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[0]` | 2 (0.12%) | 1,231 (29.51%) | +1,229 | +29.39 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[0]` | 2 (0.12%) | 1,231 (29.51%) | +1,229 | +29.39 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[0]` | 2 (0.12%) | 1,229 (29.47%) | +1,227 | +29.35 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[0]` | 2 (0.12%) | 1,229 (29.47%) | +1,227 | +29.35 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[0]` | 0 (0.00%) | 1,176 (28.19%) | +1,176 | +28.19 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[0]` | 0 (0.00%) | 1,176 (28.19%) | +1,176 | +28.19 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 1,176 (28.19%) | +1,176 | +28.19 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 803 (19.25%) | +803 | +19.25 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[i]` | 0 (0.00%) | 801 (19.20%) | +801 | +19.20 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[i]` | 0 (0.00%) | 801 (19.20%) | +801 | +19.20 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[i]` | 0 (0.00%) | 702 (16.83%) | +702 | +16.83 |
| `...mpression/CompressibleColumnBuilder$$Lambda$3018.0x00007e7fa4d254f0.apply_[i]` | 0 (0.00%) | 693 (16.61%) | +693 | +16.61 |
| `...mpression/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1_[i]` | 0 (0.00%) | 675 (16.18%) | +675 | +16.18 |
| `...n/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1$adapted_[i]` | 0 (0.00%) | 675 (16.18%) | +675 | +16.18 |
| `G1EvacuateRegionsBaseTask::work` | 17 (1.02%) | 669 (16.04%) | +652 | +15.02 |
| `G1ParScanThreadState::trim_queue_to_threshold` | 8 (0.48%) | 565 (13.55%) | +557 | +13.07 |

## CPU Top Increased Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `/usr/lib/x86_64-linux-gnu/libc.so.6` | 1,230 (73.65%) | 6,692 (69.21%) | +5,462 | -4.44 |
| `Thread::call_run` | 1,211 (72.51%) | 6,594 (68.20%) | +5,383 | -4.32 |
| `thread_native_entry` | 1,211 (72.51%) | 6,594 (68.20%) | +5,383 | -4.32 |
| `clone` | 1,211 (72.51%) | 6,594 (68.20%) | +5,383 | -4.32 |
| `GangWorker::loop` | 69 (4.13%) | 4,642 (48.01%) | +4,573 | +43.88 |
| `GangWorker::run` | 69 (4.13%) | 4,642 (48.01%) | +4,573 | +43.88 |
| `G1EvacuateRegionsBaseTask::work` | 17 (1.02%) | 3,701 (38.28%) | +3,684 | +37.26 |
| `G1EvacuateRegionsTask::scan_roots` | 13 (0.78%) | 2,869 (29.67%) | +2,856 | +28.89 |
| `G1RemSet::scan_heap_roots` | 8 (0.48%) | 2,831 (29.28%) | +2,823 | +28.80 |
| `G1ScanHRForRegionClosure::scan_heap_roots` | 8 (0.48%) | 2,829 (29.26%) | +2,821 | +28.78 |
| `.../spark/executor/Executor$TaskRunner$$Lambda$1438.0x000077a93480ace8.apply_[0]` | 0 (0.00%) | 2,704 (27.97%) | +2,704 | +27.97 |
| `java/lang/Thread.run_[0]` | 109 (6.53%) | 2,716 (28.09%) | +2,607 | +21.56 |
| `java/util/concurrent/ThreadPoolExecutor.runWorker_[0]` | 109 (6.53%) | 2,716 (28.09%) | +2,607 | +21.56 |
| `java/util/concurrent/ThreadPoolExecutor$Worker.run_[0]` | 109 (6.53%) | 2,716 (28.09%) | +2,607 | +21.56 |
| `org/apache/spark/executor/Executor$TaskRunner.run_[0]` | 105 (6.29%) | 2,711 (28.04%) | +2,606 | +21.75 |

### CPU Cache / Iterator / Serialization / GC Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `G1EvacuateRegionsBaseTask::work` | 17 (1.02%) | 3,701 (38.28%) | +3,684 | +37.26 |
| `G1EvacuateRegionsTask::scan_roots` | 13 (0.78%) | 2,869 (29.67%) | +2,856 | +28.89 |
| `G1RemSet::scan_heap_roots` | 8 (0.48%) | 2,831 (29.28%) | +2,823 | +28.80 |
| `G1ScanHRForRegionClosure::scan_heap_roots` | 8 (0.48%) | 2,829 (29.26%) | +2,821 | +28.78 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[0]` | 0 (0.00%) | 2,553 (26.40%) | +2,553 | +26.40 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[0]` | 0 (0.00%) | 2,550 (26.37%) | +2,550 | +26.37 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 2,549 (26.36%) | +2,549 | +26.36 |
| `G1ParScanThreadState::trim_queue_to_threshold` | 8 (0.48%) | 2,517 (26.03%) | +2,509 | +25.55 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[0]` | 2 (0.12%) | 2,024 (20.93%) | +2,022 | +20.81 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x000077a9347c0518.apply_[0]` | 0 (0.00%) | 2,022 (20.91%) | +2,022 | +20.91 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[0]` | 0 (0.00%) | 2,021 (20.90%) | +2,021 | +20.90 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[0]` | 0 (0.00%) | 2,021 (20.90%) | +2,021 | +20.90 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[0]` | 2 (0.12%) | 2,022 (20.91%) | +2,020 | +20.79 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[0]` | 2 (0.12%) | 2,022 (20.91%) | +2,020 | +20.79 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[0]` | 2 (0.12%) | 2,018 (20.87%) | +2,016 | +20.75 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[0]` | 2 (0.12%) | 2,016 (20.85%) | +2,014 | +20.73 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[i]` | 0 (0.00%) | 1,766 (18.26%) | +1,766 | +18.26 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[i]` | 0 (0.00%) | 1,764 (18.24%) | +1,764 | +18.24 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[i]` | 0 (0.00%) | 1,764 (18.24%) | +1,764 | +18.24 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[i]` | 0 (0.00%) | 1,557 (16.10%) | +1,557 | +16.10 |

## Allocation Top Increased Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `.../spark/executor/Executor$TaskRunner$$Lambda$1438.0x00007e7fa480b680.apply_[j]` | 0 (0.00%) | 25,390 (95.83%) | +25,390 | +95.83 |
| `org/apache/spark/scheduler/ResultTask.runTask_[j]` | 56 (3.65%) | 25,239 (95.26%) | +25,183 | +91.61 |
| `org/apache/spark/rdd/RDD.iterator_[j]` | 66 (4.30%) | 25,240 (95.27%) | +25,174 | +90.97 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[j]` | 0 (0.00%) | 25,166 (94.99%) | +25,166 | +94.99 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[j]` | 0 (0.00%) | 25,166 (94.99%) | +25,166 | +94.99 |
| `org/apache/spark/rdd/RDD.getOrCompute_[j]` | 0 (0.00%) | 25,166 (94.99%) | +25,166 | +94.99 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x00007e7fa47bdac8.apply_[j]` | 0 (0.00%) | 25,165 (94.98%) | +25,165 | +94.98 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 25,166 (94.99%) | +25,164 | +94.86 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[j]` | 2 (0.13%) | 25,165 (94.98%) | +25,163 | +94.85 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[j]` | 2 (0.13%) | 25,165 (94.98%) | +25,163 | +94.85 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[j]` | 2 (0.13%) | 25,139 (94.89%) | +25,137 | +94.76 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[j]` | 2 (0.13%) | 25,139 (94.89%) | +25,137 | +94.76 |
| `org/apache/spark/scheduler/Task.run_[j]` | 409 (26.64%) | 25,390 (95.83%) | +24,981 | +69.19 |
| `org/apache/spark/executor/Executor$TaskRunner.$anonfun$run$4_[j]` | 409 (26.64%) | 25,390 (95.83%) | +24,981 | +69.19 |
| `org/apache/spark/executor/Executor$TaskRunner.run_[j]` | 447 (29.12%) | 25,427 (95.97%) | +24,980 | +66.85 |

### Allocation Cache / Iterator / Serialization / GC Frames: `cached_ram` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[j]` | 0 (0.00%) | 25,166 (94.99%) | +25,166 | +94.99 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[j]` | 0 (0.00%) | 25,166 (94.99%) | +25,166 | +94.99 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x00007e7fa47bdac8.apply_[j]` | 0 (0.00%) | 25,165 (94.98%) | +25,165 | +94.98 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 25,166 (94.99%) | +25,164 | +94.86 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[j]` | 2 (0.13%) | 25,165 (94.98%) | +25,163 | +94.85 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[j]` | 2 (0.13%) | 25,165 (94.98%) | +25,163 | +94.85 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[j]` | 2 (0.13%) | 25,139 (94.89%) | +25,137 | +94.76 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[j]` | 2 (0.13%) | 25,139 (94.89%) | +25,137 | +94.76 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[j]` | 0 (0.00%) | 24,617 (92.92%) | +24,617 | +92.92 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 24,617 (92.92%) | +24,617 | +92.92 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 15,661 (59.11%) | +15,661 | +59.11 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[j]` | 0 (0.00%) | 15,661 (59.11%) | +15,661 | +59.11 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 15,661 (59.11%) | +15,661 | +59.11 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[j]` | 0 (0.00%) | 14,191 (53.56%) | +14,191 | +53.56 |
| `...mpression/CompressibleColumnBuilder$$Lambda$3018.0x00007e7fa4d254f0.apply_[j]` | 0 (0.00%) | 14,177 (53.51%) | +14,177 | +53.51 |
| `...n/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1$adapted_[j]` | 0 (0.00%) | 14,177 (53.51%) | +14,177 | +53.51 |
| `...mpression/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1_[j]` | 0 (0.00%) | 14,177 (53.51%) | +14,177 | +53.51 |
| `...spark/sql/execution/columnar/compression/CompressibleColumnBuilder.build$_[j]` | 0 (0.00%) | 1,966 (7.42%) | +1,966 | +7.42 |
| `.../spark/sql/execution/columnar/compression/CompressibleColumnBuilder.build_[j]` | 0 (0.00%) | 1,966 (7.42%) | +1,966 | +7.42 |
| `...efaultCachedBatchSerializer$$anon$1$$Lambda$3023.0x00007e7fa4d26dc8.apply_[j]` | 0 (0.00%) | 1,966 (7.42%) | +1,966 | +7.42 |

## Allocation Top Increased Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `.../spark/executor/Executor$TaskRunner$$Lambda$1438.0x000077a93480ace8.apply_[j]` | 0 (0.00%) | 63,330 (98.16%) | +63,330 | +98.16 |
| `java/lang/Thread.run_[j]` | 503 (32.77%) | 63,460 (98.36%) | +62,957 | +65.59 |
| `java/util/concurrent/ThreadPoolExecutor.runWorker_[j]` | 501 (32.64%) | 63,458 (98.36%) | +62,957 | +65.72 |
| `java/util/concurrent/ThreadPoolExecutor$Worker.run_[j]` | 501 (32.64%) | 63,458 (98.36%) | +62,957 | +65.72 |
| `org/apache/spark/executor/Executor$TaskRunner.run_[j]` | 447 (29.12%) | 63,380 (98.23%) | +62,933 | +69.11 |
| `org/apache/spark/scheduler/Task.run_[j]` | 409 (26.64%) | 63,330 (98.16%) | +62,921 | +71.51 |
| `org/apache/spark/executor/Executor$TaskRunner.$anonfun$run$4_[j]` | 409 (26.64%) | 63,330 (98.16%) | +62,921 | +71.51 |
| `org/apache/spark/TaskContext.runTaskWithListeners_[j]` | 407 (26.51%) | 63,321 (98.14%) | +62,914 | +71.63 |
| `org/apache/spark/util/Utils$.tryWithSafeFinally_[j]` | 447 (29.12%) | 63,355 (98.20%) | +62,908 | +69.08 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally_[j]` | 447 (29.12%) | 63,355 (98.20%) | +62,908 | +69.08 |
| `org/apache/spark/util/SparkErrorUtils.tryWithSafeFinally$_[j]` | 447 (29.12%) | 63,355 (98.20%) | +62,908 | +69.08 |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[j]` | 0 (0.00%) | 61,911 (95.96%) | +61,911 | +95.96 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 61,909 (95.95%) | +61,909 | +95.95 |
| `org/apache/spark/rdd/RDD.iterator_[j]` | 66 (4.30%) | 45,620 (70.71%) | +45,554 | +66.41 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x000077a9347c0518.apply_[j]` | 0 (0.00%) | 45,522 (70.56%) | +45,522 | +70.56 |

### Allocation Cache / Iterator / Serialization / GC Frames: `cached_evict` vs `uncached`

| Frame (inclusive) | Base Samples (%) | Target Samples (%) | Delta Samples | Delta Share (pp) |
| --- | ---: | ---: | ---: | ---: |
| `org/apache/spark/sql/execution/columnar/CachedRDDBuilder$$anon$2.next_[j]` | 0 (0.00%) | 61,911 (95.96%) | +61,911 | +95.96 |
| `...he/spark/sql/execution/columnar/DefaultCachedBatchSerializer$$anon$1.next_[j]` | 0 (0.00%) | 61,909 (95.95%) | +61,909 | +95.95 |
| `org/apache/spark/storage/BlockManager$$Lambda$1287.0x000077a9347c0518.apply_[j]` | 0 (0.00%) | 45,522 (70.56%) | +45,522 | +70.56 |
| `...e/spark/storage/BlockManager.org$apache$spark$storage$BlockManager$$doPut_[j]` | 2 (0.13%) | 45,523 (70.56%) | +45,521 | +70.43 |
| `org/apache/spark/storage/BlockManager.doPutIterator_[j]` | 2 (0.13%) | 45,523 (70.56%) | +45,521 | +70.43 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdate_[j]` | 0 (0.00%) | 45,521 (70.55%) | +45,521 | +70.55 |
| `org/apache/spark/storage/BlockManager.getOrElseUpdateRDDBlock_[j]` | 0 (0.00%) | 45,521 (70.55%) | +45,521 | +70.55 |
| `org/apache/spark/storage/BlockManager.$anonfun$doPutIterator$1_[j]` | 2 (0.13%) | 45,522 (70.56%) | +45,520 | +70.43 |
| `org/apache/spark/storage/memory/MemoryStore.putIteratorAsValues_[j]` | 2 (0.13%) | 45,501 (70.52%) | +45,499 | +70.39 |
| `org/apache/spark/storage/memory/MemoryStore.putIterator_[j]` | 2 (0.13%) | 45,500 (70.52%) | +45,498 | +70.39 |
| `...k/sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 39,467 (61.17%) | +39,467 | +61.17 |
| `.../sql/execution/columnar/compression/CompressibleColumnBuilder.appendFrom$_[j]` | 0 (0.00%) | 39,467 (61.17%) | +39,467 | +61.17 |
| `org/apache/spark/sql/execution/columnar/NativeColumnBuilder.appendFrom_[j]` | 0 (0.00%) | 39,467 (61.17%) | +39,467 | +61.17 |
| `...columnar/compression/CompressibleColumnBuilder.gatherCompressibilityStats_[j]` | 0 (0.00%) | 35,698 (55.33%) | +35,698 | +55.33 |
| `...mpression/CompressibleColumnBuilder$$Lambda$3016.0x000077a934c802c0.apply_[j]` | 0 (0.00%) | 35,689 (55.32%) | +35,689 | +55.32 |
| `...n/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1$adapted_[j]` | 0 (0.00%) | 35,689 (55.32%) | +35,689 | +55.32 |
| `...mpression/CompressibleColumnBuilder.$anonfun$gatherCompressibilityStats$1_[j]` | 0 (0.00%) | 35,689 (55.32%) | +35,689 | +55.32 |
| `...spark/sql/execution/columnar/compression/CompressibleColumnBuilder.build$_[j]` | 0 (0.00%) | 5,035 (7.80%) | +5,035 | +7.80 |
| `.../spark/sql/execution/columnar/compression/CompressibleColumnBuilder.build_[j]` | 0 (0.00%) | 5,035 (7.80%) | +5,035 | +7.80 |
| `...efaultCachedBatchSerializer$$anon$1$$Lambda$3022.0x000077a934c78000.apply_[j]` | 0 (0.00%) | 5,035 (7.80%) | +5,035 | +7.80 |
