# Spark Physical Plan Diff (`explain_diff.md`)

Key markers extracted directly from `explain_<child>.txt` (`PushedFilters`, `ReadSchema`, `DataFilters`, `PartitionFilters`, `InMemoryTableScan`, `InMemoryRelation`), followed by unified diffs against `uncached`.

## `clicks_by_region`

### Key Plan Lines

**`uncached`**:
```text
+- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
+- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
```

**`cached_ram`**:
```text
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

**`cached_evict`**:
```text
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

### Unified Diff: `uncached` vs `cached_ram`

```diff
--- uncached/explain_clicks_by_region.txt
+++ cached_ram/explain_clicks_by_region.txt
@@ -1,6 +1,6 @@
 == Parsed Logical Plan ==
 'Sort ['region ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#108L]
++- Aggregate [region#3], [region#3, count(1) AS count#358L]
    +- Project [region#3, user_id#2L, payload_00#6]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, count: bigint
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#108L]
++- Aggregate [region#3], [region#3, count(1) AS count#358L]
    +- Project [region#3, user_id#2L, payload_00#6]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#108L]
++- Aggregate [region#3], [region#3, count(1) AS count#358L]
    +- Project [region#3]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
    *(3) Sort [region#3 ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=80]
-            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#108L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=113]
+            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#358L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=48]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#112L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=83]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1112L])
                            +- *(1) Project [region#3]
                               +- *(1) Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-                                 +- *(1) ColumnarToRow
-                                    +- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
+                                 +- TableCacheQueryStage 0
+                                    +- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+                                          +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                                +- *(1) ColumnarToRow
+                                                   +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 +- == Initial Plan ==
    Sort [region#3 ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=22]
-      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#108L])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=19]
-            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#112L])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=29]
+      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#358L])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=26]
+            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1112L])
                +- Project [region#3]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-                     +- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
+                     +- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

### Unified Diff: `uncached` vs `cached_evict`

```diff
--- uncached/explain_clicks_by_region.txt
+++ cached_evict/explain_clicks_by_region.txt
@@ -1,6 +1,6 @@
 == Parsed Logical Plan ==
 'Sort ['region ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#108L]
++- Aggregate [region#3], [region#3, count(1) AS count#358L]
    +- Project [region#3, user_id#2L, payload_00#6]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, count: bigint
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#108L]
++- Aggregate [region#3], [region#3, count(1) AS count#358L]
    +- Project [region#3, user_id#2L, payload_00#6]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#108L]
++- Aggregate [region#3], [region#3, count(1) AS count#358L]
    +- Project [region#3]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
    *(3) Sort [region#3 ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=80]
-            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#108L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=113]
+            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#358L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=48]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#112L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=83]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1112L])
                            +- *(1) Project [region#3]
                               +- *(1) Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-                                 +- *(1) ColumnarToRow
-                                    +- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
+                                 +- TableCacheQueryStage 0
+                                    +- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+                                          +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                                +- *(1) ColumnarToRow
+                                                   +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 +- == Initial Plan ==
    Sort [region#3 ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=22]
-      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#108L])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=19]
-            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#112L])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=29]
+      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#358L])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=26]
+            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1112L])
                +- Project [region#3]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-                     +- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
+                     +- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

## `revenue_by_region`

### Key Plan Lines

**`uncached`**:
```text
+- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
+- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
```

**`cached_ram`**:
```text
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

**`cached_evict`**:
```text
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

### Unified Diff: `uncached` vs `cached_ram`

```diff
--- uncached/explain_revenue_by_region.txt
+++ cached_ram/explain_revenue_by_region.txt
@@ -1,6 +1,6 @@
 == Parsed Logical Plan ==
 'Sort ['region ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#123]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1623]
    +- Project [region#3, amount#4, payload_01#7]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, total_amount: double
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#123]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1623]
    +- Project [region#3, amount#4, payload_01#7]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#123]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1623]
    +- Project [region#3, amount#4]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
    *(3) Sort [region#3 ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=179]
-            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#123])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=238]
+            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1623])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=147]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#127])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=208]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2377])
                            +- *(1) Project [region#3, amount#4]
                               +- *(1) Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-                                 +- *(1) ColumnarToRow
-                                    +- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
+                                 +- TableCacheQueryStage 0
+                                    +- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+                                          +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                                +- *(1) ColumnarToRow
+                                                   +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 +- == Initial Plan ==
    Sort [region#3 ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=121]
-      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#123])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=118]
-            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#127])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=154]
+      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1623])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=151]
+            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2377])
                +- Project [region#3, amount#4]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-                     +- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
+                     +- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

### Unified Diff: `uncached` vs `cached_evict`

```diff
--- uncached/explain_revenue_by_region.txt
+++ cached_evict/explain_revenue_by_region.txt
@@ -1,6 +1,6 @@
 == Parsed Logical Plan ==
 'Sort ['region ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#123]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1623]
    +- Project [region#3, amount#4, payload_01#7]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, total_amount: double
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#123]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1623]
    +- Project [region#3, amount#4, payload_01#7]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#123]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1623]
    +- Project [region#3, amount#4]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
    *(3) Sort [region#3 ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=179]
-            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#123])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=238]
+            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1623])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=147]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#127])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=208]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2377])
                            +- *(1) Project [region#3, amount#4]
                               +- *(1) Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-                                 +- *(1) ColumnarToRow
-                                    +- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
+                                 +- TableCacheQueryStage 0
+                                    +- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+                                          +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                                +- *(1) ColumnarToRow
+                                                   +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 +- == Initial Plan ==
    Sort [region#3 ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=121]
-      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#123])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=118]
-            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#127])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=154]
+      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1623])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=151]
+            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2377])
                +- Project [region#3, amount#4]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-                     +- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
+                     +- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

## `refunds_by_user`

### Key Plan Lines

**`uncached`**:
```text
+- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
+- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
```

**`cached_ram`**:
```text
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

**`cached_evict`**:
```text
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
+- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

### Unified Diff: `uncached` vs `cached_ram`

```diff
--- uncached/explain_refunds_by_user.txt
+++ cached_ram/explain_refunds_by_user.txt
@@ -1,47 +1,55 @@
 == Parsed Logical Plan ==
 'Sort ['count DESC NULLS LAST, 'user_id ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#142L]
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2893L]
    +- Project [user_id#2L, amount#4, payload_02#8]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Analyzed Logical Plan ==
 user_id: bigint, count: bigint
-Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#142L]
+Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2893L]
    +- Project [user_id#2L, amount#4, payload_02#8]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
-Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#142L]
+Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2893L]
    +- Project [user_id#2L]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
-   *(3) Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   *(3) Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=278]
-            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#142L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=363]
+            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2893L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=246]
-                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#146L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=333]
+                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3647L])
                            +- *(1) Project [user_id#2L]
                               +- *(1) Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-                                 +- *(1) ColumnarToRow
-                                    +- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
+                                 +- TableCacheQueryStage 0
+                                    +- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+                                          +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                                +- *(1) ColumnarToRow
+                                                   +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 +- == Initial Plan ==
-   Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=220]
-      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#142L])
-         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=217]
-            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#146L])
+   Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   +- Exchange rangepartitioning(count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=279]
+      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2893L])
+         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=276]
+            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3647L])
                +- Project [user_id#2L]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-                     +- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
+                     +- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

### Unified Diff: `uncached` vs `cached_evict`

```diff
--- uncached/explain_refunds_by_user.txt
+++ cached_evict/explain_refunds_by_user.txt
@@ -1,47 +1,55 @@
 == Parsed Logical Plan ==
 'Sort ['count DESC NULLS LAST, 'user_id ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#142L]
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2893L]
    +- Project [user_id#2L, amount#4, payload_02#8]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Analyzed Logical Plan ==
 user_id: bigint, count: bigint
-Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#142L]
+Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2893L]
    +- Project [user_id#2L, amount#4, payload_02#8]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
-Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#142L]
+Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2893L]
    +- Project [user_id#2L]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
-   *(3) Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   *(3) Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=278]
-            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#142L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=363]
+            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2893L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=246]
-                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#146L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=333]
+                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3647L])
                            +- *(1) Project [user_id#2L]
                               +- *(1) Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-                                 +- *(1) ColumnarToRow
-                                    +- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
+                                 +- TableCacheQueryStage 0
+                                    +- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+                                          +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                                +- *(1) ColumnarToRow
+                                                   +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 +- == Initial Plan ==
-   Sort [count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(count#142L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=220]
-      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#142L])
-         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=217]
-            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#146L])
+   Sort [count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   +- Exchange rangepartitioning(count#2893L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=279]
+      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2893L])
+         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=276]
+            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3647L])
                +- Project [user_id#2L]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-                     +- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
+                     +- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```
