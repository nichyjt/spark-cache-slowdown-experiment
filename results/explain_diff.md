# Spark Physical Plan Diff (`explain_diff.md`)

Side-by-side Mermaid physical plan graphs (parsed from `== Final Plan ==`), key markers (`PushedFilters`, `ReadSchema`, `DataFilters`, `PartitionFilters`, `InMemoryTableScan`, `InMemoryRelation`), and unified diffs against `uncached`.

## `clicks_by_region`

### Physical Plan Graph (`== Final Plan ==`)

```mermaid
flowchart TD
    subgraph U["uncached (1,310.5 ms)"]
        U_N12["FileScan parquet\nReadSchema: 2 cols: [event_type, region]\nPushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)]"]
        U_N11["*(1) ColumnarToRow"]
        U_N10["*(1) Filter (isnotnull(event_type) AND (event_type = click))"]
        U_N9["*(1) Project [region]"]
        U_N8["*(1) HashAggregate(keys=[region], functions=[partial_count(1)])"]
        U_N7["Exchange hashpartitioning(region, 8)"]
        U_N6["ShuffleQueryStage 0"]
        U_N5["AQEShuffleRead coalesced"]
        U_N4["*(2) HashAggregate(keys=[region], functions=[count(1)])"]
        U_N3["Exchange rangepartitioning(region ASC, 8)"]
        U_N2["ShuffleQueryStage 1"]
        U_N1["AQEShuffleRead coalesced"]
        U_N0["*(3) Sort [region ASC]"]
        U_N12 --> U_N11
        U_N11 --> U_N10
        U_N10 --> U_N9
        U_N9 --> U_N8
        U_N8 --> U_N7
        U_N7 --> U_N6
        U_N6 --> U_N5
        U_N5 --> U_N4
        U_N4 --> U_N3
        U_N3 --> U_N2
        U_N2 --> U_N1
        U_N1 --> U_N0
    end
    subgraph C["cached_ram (5,540.1 ms) / cached_evict (9,435.2 ms) — identical plan"]
        C_N15["FileScan parquet\nReadSchema: ALL 50 cols (event_id, event_type, ...)\nPushedFilters: [] | DataFilters: []"]
        C_N14["*(1) ColumnarToRow"]
        C_N13["InMemoryRelation (CACHE BARRIER)\nMaterializes ALL 50 cols (event_id, event_type, ...)\nStorageLevel(memory, deserialized, 1 replicas)"]
        C_N12["InMemoryTableScan\nOutput: [event_type, region]\nFilters: [isnotnull(event_type), (event_type = click)]"]
        C_N11["TableCacheQueryStage 0"]
        C_N10["*(1) Filter (isnotnull(event_type) AND (event_type = click))"]
        C_N9["*(1) Project [region]"]
        C_N8["*(1) HashAggregate(keys=[region], functions=[partial_count(1)])"]
        C_N7["Exchange hashpartitioning(region, 8)"]
        C_N6["ShuffleQueryStage 1"]
        C_N5["AQEShuffleRead coalesced"]
        C_N4["*(2) HashAggregate(keys=[region], functions=[count(1)])"]
        C_N3["Exchange rangepartitioning(region ASC, 8)"]
        C_N2["ShuffleQueryStage 2"]
        C_N1["AQEShuffleRead coalesced"]
        C_N0["*(3) Sort [region ASC]"]
        C_N15 --> C_N14
        C_N14 --> C_N13
        C_N13 --> C_N12
        C_N12 --> C_N11
        C_N11 --> C_N10
        C_N10 --> C_N9
        C_N9 --> C_N8
        C_N8 --> C_N7
        C_N7 --> C_N6
        C_N6 --> C_N5
        C_N5 --> C_N4
        C_N4 --> C_N3
        C_N3 --> C_N2
        C_N2 --> C_N1
        C_N1 --> C_N0
    end
    style U_N12 fill:#e6f4ea,stroke:#1e8e3e,color:#111
    style C_N15 fill:#fce8e6,stroke:#d93025,color:#111
    style C_N13 fill:#fce8e6,stroke:#d93025,color:#111
    style C_N12 fill:#fef7e0,stroke:#f9ab00,color:#111
```

### Key Plan Lines

**`uncached`**:
```text
+- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
```

**`cached_ram`**:
```text
+- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

**`cached_evict`**:
```text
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
-+- Aggregate [region#3], [region#3, count(1) AS count#104L]
++- Aggregate [region#3], [region#3, count(1) AS count#354L]
    +- Project [region#3]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, count: bigint
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#104L]
++- Aggregate [region#3], [region#3, count(1) AS count#354L]
    +- Project [region#3]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#104L]
++- Aggregate [region#3], [region#3, count(1) AS count#354L]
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
-            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#104L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=113]
+            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#354L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=48]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#108L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=83]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1108L])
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
-      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#104L])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=19]
-            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#108L])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=29]
+      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#354L])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=26]
+            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1108L])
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
-+- Aggregate [region#3], [region#3, count(1) AS count#104L]
++- Aggregate [region#3], [region#3, count(1) AS count#354L]
    +- Project [region#3]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, count: bigint
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#104L]
++- Aggregate [region#3], [region#3, count(1) AS count#354L]
    +- Project [region#3]
       +- Filter (event_type#1 = click)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, count(1) AS count#104L]
++- Aggregate [region#3], [region#3, count(1) AS count#354L]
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
-            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#104L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=113]
+            +- *(2) HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#354L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=48]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#108L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=83]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1108L])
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
-      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#104L])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=19]
-            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#108L])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=29]
+      +- HashAggregate(keys=[region#3], functions=[count(1)], output=[region#3, count#354L])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=26]
+            +- HashAggregate(keys=[region#3], functions=[partial_count(1)], output=[region#3, count#1108L])
                +- Project [region#3]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = click))
-                     +- FileScan parquet [event_type#1,region#3] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = click)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,click)], ReadSchema: struct<event_type:string,region:string>
+                     +- InMemoryTableScan [event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = click)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

## `revenue_by_region`

### Physical Plan Graph (`== Final Plan ==`)

```mermaid
flowchart TD
    subgraph U["uncached (277.5 ms)"]
        U_N12["FileScan parquet\nReadSchema: 3 cols: [event_type, region, amount]\nPushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)]"]
        U_N11["*(1) ColumnarToRow"]
        U_N10["*(1) Filter (isnotnull(event_type) AND (event_type = purchase))"]
        U_N9["*(1) Project [region, amount]"]
        U_N8["*(1) HashAggregate(keys=[region], functions=[partial_sum(amount)])"]
        U_N7["Exchange hashpartitioning(region, 8)"]
        U_N6["ShuffleQueryStage 0"]
        U_N5["AQEShuffleRead coalesced"]
        U_N4["*(2) HashAggregate(keys=[region], functions=[sum(amount)])"]
        U_N3["Exchange rangepartitioning(region ASC, 8)"]
        U_N2["ShuffleQueryStage 1"]
        U_N1["AQEShuffleRead coalesced"]
        U_N0["*(3) Sort [region ASC]"]
        U_N12 --> U_N11
        U_N11 --> U_N10
        U_N10 --> U_N9
        U_N9 --> U_N8
        U_N8 --> U_N7
        U_N7 --> U_N6
        U_N6 --> U_N5
        U_N5 --> U_N4
        U_N4 --> U_N3
        U_N3 --> U_N2
        U_N2 --> U_N1
        U_N1 --> U_N0
    end
    subgraph C["cached_ram (186.1 ms) / cached_evict (3,679.8 ms) — identical plan"]
        C_N15["FileScan parquet\nReadSchema: ALL 50 cols (event_id, event_type, ...)\nPushedFilters: [] | DataFilters: []"]
        C_N14["*(1) ColumnarToRow"]
        C_N13["InMemoryRelation (CACHE BARRIER)\nMaterializes ALL 50 cols (event_id, event_type, ...)\nStorageLevel(memory, deserialized, 1 replicas)"]
        C_N12["InMemoryTableScan\nOutput: [amount, event_type, region]\nFilters: [isnotnull(event_type), (event_type = purchase)]"]
        C_N11["TableCacheQueryStage 0"]
        C_N10["*(1) Filter (isnotnull(event_type) AND (event_type = purchase))"]
        C_N9["*(1) Project [region, amount]"]
        C_N8["*(1) HashAggregate(keys=[region], functions=[partial_sum(amount)])"]
        C_N7["Exchange hashpartitioning(region, 8)"]
        C_N6["ShuffleQueryStage 1"]
        C_N5["AQEShuffleRead coalesced"]
        C_N4["*(2) HashAggregate(keys=[region], functions=[sum(amount)])"]
        C_N3["Exchange rangepartitioning(region ASC, 8)"]
        C_N2["ShuffleQueryStage 2"]
        C_N1["AQEShuffleRead coalesced"]
        C_N0["*(3) Sort [region ASC]"]
        C_N15 --> C_N14
        C_N14 --> C_N13
        C_N13 --> C_N12
        C_N12 --> C_N11
        C_N11 --> C_N10
        C_N10 --> C_N9
        C_N9 --> C_N8
        C_N8 --> C_N7
        C_N7 --> C_N6
        C_N6 --> C_N5
        C_N5 --> C_N4
        C_N4 --> C_N3
        C_N3 --> C_N2
        C_N2 --> C_N1
        C_N1 --> C_N0
    end
    style U_N12 fill:#e6f4ea,stroke:#1e8e3e,color:#111
    style C_N15 fill:#fce8e6,stroke:#d93025,color:#111
    style C_N13 fill:#fce8e6,stroke:#d93025,color:#111
    style C_N12 fill:#fef7e0,stroke:#f9ab00,color:#111
```

### Key Plan Lines

**`uncached`**:
```text
+- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
```

**`cached_ram`**:
```text
+- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

**`cached_evict`**:
```text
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
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#117]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1617]
    +- Project [region#3, amount#4]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, total_amount: double
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#117]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1617]
    +- Project [region#3, amount#4]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#117]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1617]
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
-            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#117])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=238]
+            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1617])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=147]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#121])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=208]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2371])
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
-      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#117])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=118]
-            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#121])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=154]
+      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1617])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=151]
+            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2371])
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
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#117]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1617]
    +- Project [region#3, amount#4]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
@@ -8,40 +8,48 @@
 == Analyzed Logical Plan ==
 region: string, total_amount: double
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#117]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1617]
    +- Project [region#3, amount#4]
       +- Filter (event_type#1 = purchase)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
 Sort [region#3 ASC NULLS FIRST], true
-+- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#117]
++- Aggregate [region#3], [region#3, round(sum(amount#4), 2) AS total_amount#1617]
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
-            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#117])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=238]
+            +- *(2) HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1617])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=147]
-                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#121])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=208]
+                        +- *(1) HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2371])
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
-      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#117])
-         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=118]
-            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#121])
+   +- Exchange rangepartitioning(region#3 ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=154]
+      +- HashAggregate(keys=[region#3], functions=[sum(amount#4)], output=[region#3, total_amount#1617])
+         +- Exchange hashpartitioning(region#3, 8), ENSURE_REQUIREMENTS, [plan_id=151]
+            +- HashAggregate(keys=[region#3], functions=[partial_sum(amount#4)], output=[region#3, sum#2371])
                +- Project [region#3, amount#4]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = purchase))
-                     +- FileScan parquet [event_type#1,region#3,amount#4] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = purchase)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,purchase)], ReadSchema: struct<event_type:string,region:string,amount:double>
+                     +- InMemoryTableScan [amount#4, event_type#1, region#3], [isnotnull(event_type#1), (event_type#1 = purchase)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

## `refunds_by_user`

### Physical Plan Graph (`== Final Plan ==`)

```mermaid
flowchart TD
    subgraph U["uncached (344.1 ms)"]
        U_N12["FileScan parquet\nReadSchema: 2 cols: [event_type, user_id]\nPushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)]"]
        U_N11["*(1) ColumnarToRow"]
        U_N10["*(1) Filter (isnotnull(event_type) AND (event_type = refund))"]
        U_N9["*(1) Project [user_id]"]
        U_N8["*(1) HashAggregate(keys=[user_id], functions=[partial_count(1)])"]
        U_N7["Exchange hashpartitioning(user_id, 8)"]
        U_N6["ShuffleQueryStage 0"]
        U_N5["AQEShuffleRead coalesced"]
        U_N4["*(2) HashAggregate(keys=[user_id], functions=[count(1)])"]
        U_N3["Exchange rangepartitioning(count DESC, user_id ASC, 8)"]
        U_N2["ShuffleQueryStage 1"]
        U_N1["AQEShuffleRead coalesced"]
        U_N0["*(3) Sort [count DESC, user_id ASC]"]
        U_N12 --> U_N11
        U_N11 --> U_N10
        U_N10 --> U_N9
        U_N9 --> U_N8
        U_N8 --> U_N7
        U_N7 --> U_N6
        U_N6 --> U_N5
        U_N5 --> U_N4
        U_N4 --> U_N3
        U_N3 --> U_N2
        U_N2 --> U_N1
        U_N1 --> U_N0
    end
    subgraph C["cached_ram (232.4 ms) / cached_evict (3,344.6 ms) — identical plan"]
        C_N15["FileScan parquet\nReadSchema: ALL 50 cols (event_id, event_type, ...)\nPushedFilters: [] | DataFilters: []"]
        C_N14["*(1) ColumnarToRow"]
        C_N13["InMemoryRelation (CACHE BARRIER)\nMaterializes ALL 50 cols (event_id, event_type, ...)\nStorageLevel(memory, deserialized, 1 replicas)"]
        C_N12["InMemoryTableScan\nOutput: [event_type, user_id]\nFilters: [isnotnull(event_type), (event_type = refund)]"]
        C_N11["TableCacheQueryStage 0"]
        C_N10["*(1) Filter (isnotnull(event_type) AND (event_type = refund))"]
        C_N9["*(1) Project [user_id]"]
        C_N8["*(1) HashAggregate(keys=[user_id], functions=[partial_count(1)])"]
        C_N7["Exchange hashpartitioning(user_id, 8)"]
        C_N6["ShuffleQueryStage 1"]
        C_N5["AQEShuffleRead coalesced"]
        C_N4["*(2) HashAggregate(keys=[user_id], functions=[count(1)])"]
        C_N3["Exchange rangepartitioning(count DESC, user_id ASC, 8)"]
        C_N2["ShuffleQueryStage 2"]
        C_N1["AQEShuffleRead coalesced"]
        C_N0["*(3) Sort [count DESC, user_id ASC]"]
        C_N15 --> C_N14
        C_N14 --> C_N13
        C_N13 --> C_N12
        C_N12 --> C_N11
        C_N11 --> C_N10
        C_N10 --> C_N9
        C_N9 --> C_N8
        C_N8 --> C_N7
        C_N7 --> C_N6
        C_N6 --> C_N5
        C_N5 --> C_N4
        C_N4 --> C_N3
        C_N3 --> C_N2
        C_N2 --> C_N1
        C_N1 --> C_N0
    end
    style U_N12 fill:#e6f4ea,stroke:#1e8e3e,color:#111
    style C_N15 fill:#fce8e6,stroke:#d93025,color:#111
    style C_N13 fill:#fce8e6,stroke:#d93025,color:#111
    style C_N12 fill:#fef7e0,stroke:#f9ab00,color:#111
```

### Key Plan Lines

**`uncached`**:
```text
+- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
```

**`cached_ram`**:
```text
+- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```

**`cached_evict`**:
```text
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
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#132L]
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2883L]
    +- Project [user_id#2L]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Analyzed Logical Plan ==
 user_id: bigint, count: bigint
-Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#132L]
+Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2883L]
    +- Project [user_id#2L]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
-Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#132L]
+Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2883L]
    +- Project [user_id#2L]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
-   *(3) Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   *(3) Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=278]
-            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#132L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=363]
+            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2883L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=246]
-                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#136L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=333]
+                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3637L])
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
-   Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=220]
-      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#132L])
-         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=217]
-            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#136L])
+   Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   +- Exchange rangepartitioning(count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=279]
+      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2883L])
+         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=276]
+            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3637L])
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
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#132L]
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2883L]
    +- Project [user_id#2L]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Analyzed Logical Plan ==
 user_id: bigint, count: bigint
-Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#132L]
+Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2883L]
    +- Project [user_id#2L]
       +- Filter (event_type#1 = refund)
          +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
 
 == Optimized Logical Plan ==
-Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
-+- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#132L]
+Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true
++- Aggregate [user_id#2L], [user_id#2L, count(1) AS count#2883L]
    +- Project [user_id#2L]
       +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-         +- Relation [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] parquet
+         +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+               +- *(1) ColumnarToRow
+                  +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
 
 == Physical Plan ==
 AdaptiveSparkPlan isFinalPlan=true
 +- == Final Plan ==
-   *(3) Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   *(3) Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
    +- AQEShuffleRead coalesced
-      +- ShuffleQueryStage 1
-         +- Exchange rangepartitioning(count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=278]
-            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#132L])
+      +- ShuffleQueryStage 2
+         +- Exchange rangepartitioning(count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=363]
+            +- *(2) HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2883L])
                +- AQEShuffleRead coalesced
-                  +- ShuffleQueryStage 0
-                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=246]
-                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#136L])
+                  +- ShuffleQueryStage 1
+                     +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=333]
+                        +- *(1) HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3637L])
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
-   Sort [count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
-   +- Exchange rangepartitioning(count#132L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=220]
-      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#132L])
-         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=217]
-            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#136L])
+   Sort [count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST], true, 0
+   +- Exchange rangepartitioning(count#2883L DESC NULLS LAST, user_id#2L ASC NULLS FIRST, 8), ENSURE_REQUIREMENTS, [plan_id=279]
+      +- HashAggregate(keys=[user_id#2L], functions=[count(1)], output=[user_id#2L, count#2883L])
+         +- Exchange hashpartitioning(user_id#2L, 8), ENSURE_REQUIREMENTS, [plan_id=276]
+            +- HashAggregate(keys=[user_id#2L], functions=[partial_count(1)], output=[user_id#2L, count#3637L])
                +- Project [user_id#2L]
                   +- Filter (isnotnull(event_type#1) AND (event_type#1 = refund))
-                     +- FileScan parquet [event_type#1,user_id#2L] Batched: true, DataFilters: [isnotnull(event_type#1), (event_type#1 = refund)], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [IsNotNull(event_type), EqualTo(event_type,refund)], ReadSchema: struct<event_type:string,user_id:bigint>
+                     +- InMemoryTableScan [event_type#1, user_id#2L], [isnotnull(event_type#1), (event_type#1 = refund)]
+                           +- InMemoryRelation [event_id#0L, event_type#1, user_id#2L, region#3, amount#4, event_ts#5L, payload_00#6, payload_01#7, payload_02#8, payload_03#9, payload_04#10, payload_05#11, payload_06#12, payload_07#13, payload_08#14, payload_09#15, payload_10#16, payload_11#17, payload_12#18, payload_13#19, payload_14#20, payload_15#21, payload_16#22, payload_17#23, ... 26 more fields], StorageLevel(memory, deserialized, 1 replicas)
+                                 +- *(1) ColumnarToRow
+                                    +- FileScan parquet [event_id#0L,event_type#1,user_id#2L,region#3,amount#4,event_ts#5L,payload_00#6,payload_01#7,payload_02#8,payload_03#9,payload_04#10,payload_05#11,payload_06#12,payload_07#13,payload_08#14,payload_09#15,payload_10#16,payload_11#17,payload_12#18,payload_13#19,payload_14#20,payload_15#21,payload_16#22,payload_17#23,... 26 more fields] Batched: true, DataFilters: [], Format: Parquet, Location: InMemoryFileIndex(1 paths)[file:/workspace/data/events.parquet], PartitionFilters: [], PushedFilters: [], ReadSchema: struct<event_id:bigint,event_type:string,user_id:bigint,region:string,amount:double,event_ts:bigi...
```
