package com.example.sparkcache;

import org.apache.spark.sql.Dataset;
import org.apache.spark.sql.Row;
import org.apache.spark.sql.execution.ExplainMode;
import org.apache.spark.storage.StorageLevel;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.BiConsumer;
import java.util.function.Function;

/**
 * Minimal DAG abstraction modeling a naive ETL auto-cache heuristic:
 * if autoCache is enabled and a node has out-degree > 1, it calls persist(level)
 * lazily before fan-out children execute.
 */
public final class DagNode {

    public static final class ChildResult {
        private final String name;
        private final double wallTimeMs;
        private final String explainPlan;
        private final List<Row> rows;

        public ChildResult(String name, double wallTimeMs, String explainPlan, List<Row> rows) {
            this.name = name;
            this.wallTimeMs = wallTimeMs;
            this.explainPlan = explainPlan;
            this.rows = rows;
        }

        public String getName() {
            return name;
        }

        public double getWallTimeMs() {
            return wallTimeMs;
        }

        public String getExplainPlan() {
            return explainPlan;
        }

        public List<Row> getRows() {
            return rows;
        }
    }

    private final String name;
    private final Function<Dataset<Row>, Dataset<Row>> transform;
    private final List<DagNode> children = new ArrayList<>();

    public DagNode(String name, Function<Dataset<Row>, Dataset<Row>> transform) {
        this.name = name;
        this.transform = transform;
    }

    public DagNode addChild(DagNode child) {
        this.children.add(child);
        return this;
    }

    public String getName() {
        return name;
    }

    public List<DagNode> getChildren() {
        return Collections.unmodifiableList(children);
    }

    public List<ChildResult> execute(
            Dataset<Row> input,
            boolean autoCache,
            StorageLevel level,
            Path outDir,
            BiConsumer<String, Dataset<Row>> afterChild
    ) throws IOException {
        validateStorageLevel(level);
        if (autoCache && !StorageLevel.MEMORY_ONLY().equals(level)) {
            throw new IllegalArgumentException(
                    "autoCache=true requires StorageLevel.MEMORY_ONLY(), got: " + level.description()
            );
        }

        Dataset<Row> current = transform.apply(input);
        if (autoCache && children.size() > 1) {
            current = current.persist(level);
        }

        List<ChildResult> results = new ArrayList<>();
        if (children.isEmpty()) {
            long startNs = System.nanoTime();
            List<Row> rows = current.collectAsList();
            long elapsedNs = System.nanoTime() - startNs;
            double wallTimeMs = Math.round((elapsedNs / 1_000_000.0) * 100.0) / 100.0;

            String explainPlan = current.queryExecution().explainString(ExplainMode.fromString("extended"));
            if (outDir != null) {
                Files.createDirectories(outDir);
                Files.writeString(outDir.resolve("explain_" + name + ".txt"), explainPlan, StandardCharsets.UTF_8);
            }
            if (afterChild != null) {
                afterChild.accept(name, current);
            }
            results.add(new ChildResult(name, wallTimeMs, explainPlan, rows));
            return results;
        }

        for (DagNode child : children) {
            results.addAll(child.execute(current, autoCache, level, outDir, afterChild));
        }
        return results;
    }

    public static void validateStorageLevel(StorageLevel level) {
        if (level == null || (!StorageLevel.NONE().equals(level) && !StorageLevel.MEMORY_ONLY().equals(level))) {
            String desc = level == null ? "null" : level.description();
            throw new IllegalArgumentException(
                    "Forbidden storage level '" + desc + "'. Only NONE and MEMORY_ONLY are allowed (no disk spill)."
            );
        }
    }
}
