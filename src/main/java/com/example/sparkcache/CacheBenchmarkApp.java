package com.example.sparkcache;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import org.apache.spark.SparkConf;
import org.apache.spark.sql.Dataset;
import org.apache.spark.sql.Row;
import org.apache.spark.sql.SparkSession;
import org.apache.spark.sql.functions;
import org.apache.spark.storage.StorageLevel;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Entry point for both synthetic Parquet generation (--mode=generate)
 * and the 3-scenario naive auto-cache benchmark (--mode=run).
 */
public final class CacheBenchmarkApp {

    private static final ObjectMapper MAPPER = new ObjectMapper().enable(SerializationFeature.INDENT_OUTPUT);

    private CacheBenchmarkApp() {
    }

    public static void main(String[] args) throws Exception {
        Map<String, String> opts = parseArgs(args);

        String mode = opts.getOrDefault("mode", "run");
        String scenario = opts.getOrDefault("scenario", "uncached");
        boolean autoCache = Boolean.parseBoolean(opts.getOrDefault("auto-cache", "false"));
        StorageLevel storageLevel = parseStorageLevel(opts.getOrDefault("storage-level", "NONE"));
        String dataDir = opts.getOrDefault("data-dir", "/workspace/data/events.parquet");
        String outDirStr = opts.getOrDefault("out-dir", "/workspace/results/raw/" + scenario);
        long numRows = Long.parseLong(opts.getOrDefault("rows", String.valueOf(DataGenerator.DEFAULT_NUM_ROWS)));
        int numCols = Integer.parseInt(opts.getOrDefault("cols", String.valueOf(DataGenerator.DEFAULT_NUM_COLS)));
        String master = opts.getOrDefault("master", "local[4]");

        DagNode.validateStorageLevel(storageLevel);

        if ("generate".equalsIgnoreCase(mode)) {
            runGenerate(dataDir, numRows, numCols, master);
        } else if ("run".equalsIgnoreCase(mode)) {
            runBenchmark(scenario, autoCache, storageLevel, dataDir, Path.of(outDirStr), master);
        } else {
            throw new IllegalArgumentException("Unknown --mode='" + mode + "'. Expected 'generate' or 'run'.");
        }
    }

    private static void runGenerate(String dataDir, long numRows, int numCols, String master) {
        SparkSession spark = SparkSession.builder()
                .appName("cache-spark-fail-generate")
                .master(master)
                .config("spark.ui.enabled", "false")
                .config("spark.sql.parquet.filterPushdown", "true")
                .config("spark.hadoop.parquet.block.size", DataGenerator.PARQUET_BLOCK_SIZE_BYTES)
                .getOrCreate();
        try {
            long startNs = System.nanoTime();
            DataGenerator.generate(spark, dataDir, numRows, numCols);
            double elapsedSec = (System.nanoTime() - startNs) / 1_000_000_000.0;
            System.out.printf(
                    Locale.ROOT,
                    "Generated Parquet dataset at %s (rows=%d, cols=%d) in %.2fs%n",
                    dataDir, numRows, numCols, elapsedSec
            );
        } finally {
            spark.stop();
        }
    }

    private static void runBenchmark(
            String scenario,
            boolean autoCache,
            StorageLevel storageLevel,
            String dataDir,
            Path outDir,
            String master
    ) throws IOException {
        if (autoCache && !StorageLevel.MEMORY_ONLY().equals(storageLevel)) {
            throw new IllegalArgumentException(
                    "--auto-cache=true requires --storage-level=MEMORY_ONLY (no disk spill), got: " + storageLevel.description()
            );
        }

        Files.createDirectories(outDir);

        SparkSession.Builder builder = SparkSession.builder()
                .appName("cache-spark-fail-" + scenario)
                .master(master)
                .config("spark.ui.enabled", "false")
                .config("spark.sql.shuffle.partitions", "8")
                .config("spark.sql.parquet.filterPushdown", "true");

        String memFrac = System.getProperty("spark.memory.fraction");
        if (memFrac != null && !memFrac.isBlank()) {
            builder.config("spark.memory.fraction", memFrac);
        }
        String storageFrac = System.getProperty("spark.memory.storageFraction");
        if (storageFrac != null && !storageFrac.isBlank()) {
            builder.config("spark.memory.storageFraction", storageFrac);
        }

        SparkSession spark = builder.getOrCreate();
        MetricsSparkListener listener = new MetricsSparkListener();
        spark.sparkContext().addSparkListener(listener);

        Map<String, Object> sparkConfigSnapshot = captureSparkConfig(spark.sparkContext().getConf());
        List<DagNode.ChildResult> childResults;
        double totalWallTimeMs;

        try {
            long startNs = System.nanoTime();

            Dataset<Row> rawEvents = spark.read().parquet(dataDir);

            DagNode root = new DagNode("raw_events", df -> df);
            root.addChild(new DagNode("clicks_by_region", df ->
                    df.filter("event_type = 'click'")
                            .select("region", "user_id", "payload_00")
                            .groupBy("region")
                            .count()
                            .orderBy("region")
            ));
            root.addChild(new DagNode("revenue_by_region", df ->
                    df.filter("event_type = 'purchase'")
                            .select("region", "amount", "payload_01")
                            .groupBy("region")
                            .agg(functions.round(functions.sum("amount"), 2).alias("total_amount"))
                            .orderBy("region")
            ));
            root.addChild(new DagNode("refunds_by_user", df ->
                    df.filter("event_type = 'refund'")
                            .select("user_id", "amount", "payload_02")
                            .groupBy("user_id")
                            .count()
                            .orderBy(functions.desc("count"), functions.asc("user_id"))
            ));

            childResults = root.execute(
                    rawEvents,
                    autoCache,
                    storageLevel,
                    outDir,
                    (childName, df) -> listener.snapshotStorage(childName, spark.sparkContext())
            );

            totalWallTimeMs = roundMs((System.nanoTime() - startNs) / 1_000_000.0);
        } finally {
            // Stop flushes LiveListenerBus so final onTaskEnd/onStageCompleted events are recorded.
            spark.stop();
        }

        writeTimingsJson(outDir.resolve("timings.json"), scenario, autoCache, storageLevel, totalWallTimeMs, childResults, sparkConfigSnapshot);
        writeOutputsJson(outDir.resolve("outputs.json"), scenario, childResults);
        listener.writeJson(outDir.resolve("spark_metrics.json"));

        System.out.printf(
                Locale.ROOT,
                "Scenario=%s autoCache=%s storageLevel=%s totalWallTimeMs=%.2f diskBytesSpilled=%d finalDiskSizeBytes=%d%n",
                scenario, autoCache, storageLevelName(storageLevel), totalWallTimeMs,
                listener.getDiskBytesSpilled(), listener.getFinalDiskSizeBytes()
        );
    }

    private static Map<String, Object> captureSparkConfig(SparkConf conf) {
        Map<String, Object> cfg = new LinkedHashMap<>();
        cfg.put("spark.master", conf.get("spark.master", "unknown"));
        cfg.put("spark.sql.shuffle.partitions", conf.get("spark.sql.shuffle.partitions", "unknown"));
        cfg.put("spark.sql.parquet.filterPushdown", conf.get("spark.sql.parquet.filterPushdown", "unknown"));
        cfg.put("spark.sql.adaptive.enabled", conf.get("spark.sql.adaptive.enabled", "true"));
        cfg.put("spark.memory.fraction", conf.get("spark.memory.fraction", "0.6"));
        cfg.put("spark.memory.storageFraction", conf.get("spark.memory.storageFraction", "0.5"));
        cfg.put("jvmMaxMemoryBytes", Runtime.getRuntime().maxMemory());
        cfg.put("javaVersion", System.getProperty("java.version", "unknown"));
        return cfg;
    }

    private static void writeTimingsJson(
            Path path,
            String scenario,
            boolean autoCache,
            StorageLevel storageLevel,
            double totalWallTimeMs,
            List<DagNode.ChildResult> childResults,
            Map<String, Object> sparkConfigSnapshot
    ) throws IOException {
        Map<String, Object> children = new LinkedHashMap<>();
        for (DagNode.ChildResult cr : childResults) {
            children.put(cr.getName(), cr.getWallTimeMs());
        }

        Map<String, Object> root = new LinkedHashMap<>();
        root.put("scenario", scenario);
        root.put("autoCache", autoCache);
        root.put("storageLevel", storageLevelName(storageLevel));
        root.put("totalWallTimeMs", totalWallTimeMs);
        root.put("children", children);
        root.put("sparkConfig", sparkConfigSnapshot);
        MAPPER.writeValue(path.toFile(), root);
    }

    private static void writeOutputsJson(
            Path path,
            String scenario,
            List<DagNode.ChildResult> childResults
    ) throws IOException {
        Map<String, Object> childrenOut = new LinkedHashMap<>();
        for (DagNode.ChildResult cr : childResults) {
            String name = cr.getName();
            List<Row> rows = cr.getRows();
            if ("clicks_by_region".equals(name)) {
                List<Map<String, Object>> list = new ArrayList<>(rows.size());
                for (Row r : rows) {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("region", r.getString(0));
                    m.put("count", r.getLong(1));
                    list.add(m);
                }
                childrenOut.put(name, list);
            } else if ("revenue_by_region".equals(name)) {
                List<Map<String, Object>> list = new ArrayList<>(rows.size());
                for (Row r : rows) {
                    Map<String, Object> m = new LinkedHashMap<>();
                    m.put("region", r.getString(0));
                    m.put("total_amount", r.getDouble(1));
                    list.add(m);
                }
                childrenOut.put(name, list);
            } else if ("refunds_by_user".equals(name)) {
                long sumOfCounts = 0L;
                MessageDigest digest = newSha256();
                List<Map<String, Object>> top50 = new ArrayList<>(Math.min(50, rows.size()));
                for (int i = 0; i < rows.size(); i++) {
                    Row r = rows.get(i);
                    long userId = r.getLong(0);
                    long count = r.getLong(1);
                    sumOfCounts += count;
                    digest.update((userId + ":" + count + "\n").getBytes(StandardCharsets.UTF_8));
                    if (i < 50) {
                        Map<String, Object> m = new LinkedHashMap<>();
                        m.put("user_id", userId);
                        m.put("count", count);
                        top50.add(m);
                    }
                }
                Map<String, Object> summary = new LinkedHashMap<>();
                summary.put("rowCount", rows.size());
                summary.put("sumOfCounts", sumOfCounts);
                summary.put("sha256", toHex(digest.digest()));
                summary.put("top50Rows", top50);
                childrenOut.put(name, summary);
            }
        }

        Map<String, Object> root = new LinkedHashMap<>();
        root.put("scenario", scenario);
        root.put("children", childrenOut);
        MAPPER.writeValue(path.toFile(), root);
    }

    private static StorageLevel parseStorageLevel(String raw) {
        String normalized = raw.trim().toUpperCase(Locale.ROOT);
        return switch (normalized) {
            case "NONE" -> StorageLevel.NONE();
            case "MEMORY_ONLY" -> StorageLevel.MEMORY_ONLY();
            default -> throw new IllegalArgumentException(
                    "Unsupported --storage-level='" + raw + "'. Only NONE and MEMORY_ONLY are allowed (no disk spill)."
            );
        };
    }

    private static String storageLevelName(StorageLevel level) {
        if (StorageLevel.MEMORY_ONLY().equals(level)) {
            return "MEMORY_ONLY";
        }
        if (StorageLevel.NONE().equals(level)) {
            return "NONE";
        }
        return level.description();
    }

    private static Map<String, String> parseArgs(String[] args) {
        Map<String, String> opts = new LinkedHashMap<>();
        for (String arg : args) {
            if (!arg.startsWith("--")) {
                throw new IllegalArgumentException("Expected --key=value argument, got: " + arg);
            }
            int eq = arg.indexOf('=');
            if (eq <= 2) {
                throw new IllegalArgumentException("Expected --key=value argument, got: " + arg);
            }
            String key = arg.substring(2, eq).trim();
            String value = arg.substring(eq + 1).trim();
            opts.put(key, value);
        }
        return opts;
    }

    private static MessageDigest newSha256() {
        try {
            return MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 not available", e);
        }
    }

    private static String toHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) {
            sb.append(Character.forDigit((b >>> 4) & 0xF, 16));
            sb.append(Character.forDigit(b & 0xF, 16));
        }
        return sb.toString();
    }

    private static double roundMs(double ms) {
        return Math.round(ms * 100.0) / 100.0;
    }
}
