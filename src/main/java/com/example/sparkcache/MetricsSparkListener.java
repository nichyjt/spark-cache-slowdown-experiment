package com.example.sparkcache;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import org.apache.spark.SparkContext;
import org.apache.spark.executor.TaskMetrics;
import org.apache.spark.scheduler.SparkListener;
import org.apache.spark.scheduler.SparkListenerBlockUpdated;
import org.apache.spark.scheduler.SparkListenerJobEnd;
import org.apache.spark.scheduler.SparkListenerStageCompleted;
import org.apache.spark.scheduler.SparkListenerTaskEnd;
import org.apache.spark.scheduler.SparkListenerUnpersistRDD;
import org.apache.spark.scheduler.StageInfo;
import org.apache.spark.storage.BlockId;
import org.apache.spark.storage.BlockUpdatedInfo;
import org.apache.spark.storage.RDDInfo;
import scala.Tuple2;
import scala.collection.Iterator;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Thread-safe SparkListener capturing task/stage metrics, RDD storage snapshots,
 * and BlockManager RDD block cache/eviction events.
 */
public final class MetricsSparkListener extends SparkListener {

    private final AtomicLong taskCount = new AtomicLong();
    private final AtomicLong jobCount = new AtomicLong();
    private final AtomicLong executorRunTimeMs = new AtomicLong();
    private final AtomicLong executorCpuTimeNs = new AtomicLong();
    private final AtomicLong jvmGCTimeMs = new AtomicLong();
    private final AtomicLong memoryBytesSpilled = new AtomicLong();
    private final AtomicLong diskBytesSpilled = new AtomicLong();
    private final AtomicLong peakExecutionMemory = new AtomicLong();
    private final AtomicLong inputBytesRead = new AtomicLong();
    private final AtomicLong inputRecordsRead = new AtomicLong();
    private final AtomicLong shuffleReadBytes = new AtomicLong();
    private final AtomicLong shuffleWriteBytes = new AtomicLong();
    private final AtomicLong outputBytes = new AtomicLong();

    private final AtomicLong cachedPartitionsMax = new AtomicLong();
    private final AtomicLong cachedPartitionsFinal = new AtomicLong();
    private final AtomicLong maxMemSizeBytes = new AtomicLong();
    private final AtomicLong finalMemSizeBytes = new AtomicLong();
    private final AtomicLong finalDiskSizeBytes = new AtomicLong();

    private final AtomicLong rddBlockUpdates = new AtomicLong();
    private final AtomicLong rddBlockCacheAdds = new AtomicLong();
    private final AtomicLong rddBlockEvictionsOrDrops = new AtomicLong();
    private final AtomicLong rddBlockDiskSpills = new AtomicLong();
    private final AtomicLong unpersistCount = new AtomicLong();
    private final AtomicLong maxLiveRddBlocks = new AtomicLong();
    private final AtomicLong maxLiveRddMemBytes = new AtomicLong();

    private final ConcurrentHashMap<String, Long> liveRddBlockSizes = new ConcurrentHashMap<>();
    private final AtomicLong liveRddMemBytes = new AtomicLong();

    private final List<Map<String, Object>> stages = Collections.synchronizedList(new ArrayList<>());
    private final List<Map<String, Object>> storageSnapshots = Collections.synchronizedList(new ArrayList<>());

    @Override
    public void onTaskEnd(SparkListenerTaskEnd taskEnd) {
        taskCount.incrementAndGet();
        TaskMetrics m = taskEnd.taskMetrics();
        if (m == null) {
            return;
        }
        executorRunTimeMs.addAndGet(m.executorRunTime());
        executorCpuTimeNs.addAndGet(m.executorCpuTime());
        jvmGCTimeMs.addAndGet(m.jvmGCTime());
        memoryBytesSpilled.addAndGet(m.memoryBytesSpilled());
        diskBytesSpilled.addAndGet(m.diskBytesSpilled());
        peakExecutionMemory.accumulateAndGet(m.peakExecutionMemory(), Math::max);

        if (m.inputMetrics() != null) {
            inputBytesRead.addAndGet(m.inputMetrics().bytesRead());
            inputRecordsRead.addAndGet(m.inputMetrics().recordsRead());
        }
        if (m.shuffleReadMetrics() != null) {
            shuffleReadBytes.addAndGet(m.shuffleReadMetrics().totalBytesRead());
        }
        if (m.shuffleWriteMetrics() != null) {
            shuffleWriteBytes.addAndGet(m.shuffleWriteMetrics().bytesWritten());
        }
        if (m.outputMetrics() != null) {
            outputBytes.addAndGet(m.outputMetrics().bytesWritten());
        }
    }

    @Override
    public void onStageCompleted(SparkListenerStageCompleted stageCompleted) {
        StageInfo info = stageCompleted.stageInfo();
        if (info == null) {
            return;
        }
        Map<String, Object> stage = new LinkedHashMap<>();
        stage.put("stageId", info.stageId());
        stage.put("attemptNumber", info.attemptNumber());
        stage.put("name", info.name());
        stage.put("numTasks", info.numTasks());

        TaskMetrics m = info.taskMetrics();
        if (m != null) {
            stage.put("executorRunTimeMs", m.executorRunTime());
            stage.put("executorCpuTimeNs", m.executorCpuTime());
            stage.put("jvmGCTimeMs", m.jvmGCTime());
            stage.put("memoryBytesSpilled", m.memoryBytesSpilled());
            stage.put("diskBytesSpilled", m.diskBytesSpilled());
            stage.put("peakExecutionMemory", m.peakExecutionMemory());
            stage.put("inputBytesRead", m.inputMetrics() != null ? m.inputMetrics().bytesRead() : 0L);
            stage.put("inputRecordsRead", m.inputMetrics() != null ? m.inputMetrics().recordsRead() : 0L);
            stage.put("shuffleReadBytes", m.shuffleReadMetrics() != null ? m.shuffleReadMetrics().totalBytesRead() : 0L);
            stage.put("shuffleWriteBytes", m.shuffleWriteMetrics() != null ? m.shuffleWriteMetrics().bytesWritten() : 0L);
            stage.put("outputBytes", m.outputMetrics() != null ? m.outputMetrics().bytesWritten() : 0L);
        }
        stages.add(stage);
    }

    @Override
    public void onJobEnd(SparkListenerJobEnd jobEnd) {
        jobCount.incrementAndGet();
    }

    @Override
    public void onUnpersistRDD(SparkListenerUnpersistRDD unpersistRDD) {
        unpersistCount.incrementAndGet();
    }

    @Override
    public void onBlockUpdated(SparkListenerBlockUpdated blockUpdated) {
        BlockUpdatedInfo info = blockUpdated.blockUpdatedInfo();
        if (info == null) {
            return;
        }
        BlockId blockId = info.blockId();
        if (blockId == null || !blockId.isRDD()) {
            return;
        }

        rddBlockUpdates.incrementAndGet();
        String name = blockId.name();
        long memSize = info.memSize();
        long diskSize = info.diskSize();

        if (diskSize > 0) {
            rddBlockDiskSpills.incrementAndGet();
        }

        if (memSize > 0) {
            Long prev = liveRddBlockSizes.put(name, memSize);
            long delta = memSize - (prev == null ? 0L : prev);
            long currentTotal = liveRddMemBytes.addAndGet(delta);
            if (prev == null || prev == 0L) {
                rddBlockCacheAdds.incrementAndGet();
            }
            maxLiveRddBlocks.accumulateAndGet(liveRddBlockSizes.size(), Math::max);
            maxLiveRddMemBytes.accumulateAndGet(currentTotal, Math::max);
        } else if (diskSize == 0) {
            Long prev = liveRddBlockSizes.remove(name);
            if (prev != null && prev > 0L) {
                liveRddMemBytes.addAndGet(-prev);
                rddBlockEvictionsOrDrops.incrementAndGet();
            }
        }
    }

    public void snapshotStorage(String childName, SparkContext sc) {
        RDDInfo[] rddInfos = sc.getRDDStorageInfo();
        long totalCachedPartitions = 0L;
        long totalPartitions = 0L;
        long totalMemSize = 0L;
        long totalDiskSize = 0L;

        List<Map<String, Object>> rdds = new ArrayList<>();
        for (RDDInfo rdd : rddInfos) {
            totalCachedPartitions += rdd.numCachedPartitions();
            totalPartitions += rdd.numPartitions();
            totalMemSize += rdd.memSize();
            totalDiskSize += rdd.diskSize();

            Map<String, Object> r = new LinkedHashMap<>();
            r.put("id", rdd.id());
            r.put("name", rdd.name());
            r.put("storageLevel", rdd.storageLevel().description());
            r.put("numCachedPartitions", rdd.numCachedPartitions());
            r.put("numPartitions", rdd.numPartitions());
            r.put("memSizeBytes", rdd.memSize());
            r.put("diskSizeBytes", rdd.diskSize());
            rdds.add(r);
        }

        cachedPartitionsMax.accumulateAndGet(totalCachedPartitions, Math::max);
        cachedPartitionsFinal.set(totalCachedPartitions);
        maxMemSizeBytes.accumulateAndGet(totalMemSize, Math::max);
        finalMemSizeBytes.set(totalMemSize);
        finalDiskSizeBytes.set(totalDiskSize);

        Map<String, Object> execMem = new LinkedHashMap<>();
        Iterator<Tuple2<String, Tuple2<Object, Object>>> it = sc.getExecutorMemoryStatus().iterator();
        while (it.hasNext()) {
            Tuple2<String, Tuple2<Object, Object>> entry = it.next();
            Map<String, Object> mem = new LinkedHashMap<>();
            mem.put("maxMemBytes", ((Number) entry._2()._1()).longValue());
            mem.put("remainingMemBytes", ((Number) entry._2()._2()).longValue());
            execMem.put(entry._1(), mem);
        }

        Map<String, Object> snap = new LinkedHashMap<>();
        snap.put("child", childName);
        snap.put("numCachedPartitions", totalCachedPartitions);
        snap.put("numPartitions", totalPartitions);
        snap.put("memSizeBytes", totalMemSize);
        snap.put("diskSizeBytes", totalDiskSize);
        snap.put("rdds", rdds);
        snap.put("executorMemoryStatus", execMem);
        storageSnapshots.add(snap);
    }

    public long getDiskBytesSpilled() {
        return diskBytesSpilled.get();
    }

    public long getFinalDiskSizeBytes() {
        return finalDiskSizeBytes.get();
    }

    public Map<String, Object> toMap() {
        Map<String, Object> totals = new LinkedHashMap<>();
        totals.put("taskCount", taskCount.get());
        totals.put("jobCount", jobCount.get());
        totals.put("executorRunTimeMs", executorRunTimeMs.get());
        totals.put("executorCpuTimeNs", executorCpuTimeNs.get());
        totals.put("executorCpuTimeMs", Math.round((executorCpuTimeNs.get() / 1_000_000.0) * 100.0) / 100.0);
        totals.put("jvmGCTimeMs", jvmGCTimeMs.get());
        totals.put("memoryBytesSpilled", memoryBytesSpilled.get());
        totals.put("diskBytesSpilled", diskBytesSpilled.get());
        totals.put("peakExecutionMemory", peakExecutionMemory.get());
        totals.put("inputBytesRead", inputBytesRead.get());
        totals.put("inputRecordsRead", inputRecordsRead.get());
        totals.put("shuffleReadBytes", shuffleReadBytes.get());
        totals.put("shuffleWriteBytes", shuffleWriteBytes.get());
        totals.put("outputBytes", outputBytes.get());

        Map<String, Object> storage = new LinkedHashMap<>();
        storage.put("cachedPartitionsMax", cachedPartitionsMax.get());
        storage.put("cachedPartitionsFinal", cachedPartitionsFinal.get());
        storage.put("maxMemSizeBytes", maxMemSizeBytes.get());
        storage.put("finalMemSizeBytes", finalMemSizeBytes.get());
        storage.put("finalDiskSizeBytes", finalDiskSizeBytes.get());
        storage.put("rddBlockUpdates", rddBlockUpdates.get());
        storage.put("rddBlockCacheAdds", rddBlockCacheAdds.get());
        storage.put("rddBlockEvictionsOrDrops", rddBlockEvictionsOrDrops.get());
        storage.put("rddBlockDiskSpills", rddBlockDiskSpills.get());
        storage.put("unpersistCount", unpersistCount.get());
        storage.put("maxLiveRddBlocks", maxLiveRddBlocks.get());
        storage.put("maxLiveRddMemBytes", maxLiveRddMemBytes.get());
        synchronized (storageSnapshots) {
            storage.put("snapshots", new ArrayList<>(storageSnapshots));
        }

        Map<String, Object> root = new LinkedHashMap<>();
        root.put("totals", totals);
        root.put("storage", storage);
        synchronized (stages) {
            root.put("stages", new ArrayList<>(stages));
        }
        return root;
    }

    public void writeJson(Path path) throws IOException {
        Files.createDirectories(path.getParent());
        ObjectMapper mapper = new ObjectMapper().enable(SerializationFeature.INDENT_OUTPUT);
        mapper.writeValue(path.toFile(), toMap());
    }
}
