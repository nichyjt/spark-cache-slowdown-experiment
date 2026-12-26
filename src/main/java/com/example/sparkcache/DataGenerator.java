package com.example.sparkcache;

import org.apache.spark.sql.Column;
import org.apache.spark.sql.Dataset;
import org.apache.spark.sql.Row;
import org.apache.spark.sql.SaveMode;
import org.apache.spark.sql.SparkSession;
import org.apache.spark.sql.types.DataTypes;

import static org.apache.spark.sql.functions.col;
import static org.apache.spark.sql.functions.concat;
import static org.apache.spark.sql.functions.concat_ws;
import static org.apache.spark.sql.functions.hash;
import static org.apache.spark.sql.functions.lit;
import static org.apache.spark.sql.functions.md5;
import static org.apache.spark.sql.functions.pmod;
import static org.apache.spark.sql.functions.round;
import static org.apache.spark.sql.functions.substring;
import static org.apache.spark.sql.functions.when;

/**
 * Deterministic wide event-log Parquet dataset generator.
 * Produces 6 core columns plus (numCols - 6) semi-random string payload columns
 * designed to resist RLE collapse so in-memory caching and serialization costs are realistic.
 * Rows are range-partitioned and sorted by (event_type, event_id) with 16 MB row groups
 * so Parquet min/max statistics prune ~95% of data for selective event_type filters.
 */
public final class DataGenerator {

    public static final long DEFAULT_NUM_ROWS = 600_000L;
    public static final int DEFAULT_NUM_COLS = 50;
    public static final int CORE_COLS = 6;
    public static final int DEFAULT_PARTITIONS = 16;
    public static final int PAYLOAD_LENGTH = 16;
    public static final String PARQUET_BLOCK_SIZE_BYTES = "16777216";

    private DataGenerator() {
    }

    public static void generate(SparkSession spark, String outputPath, long numRows, int numCols) {
        if (numRows <= 0) {
            throw new IllegalArgumentException("numRows must be positive, got: " + numRows);
        }
        if (numCols < CORE_COLS) {
            throw new IllegalArgumentException("numCols must be >= " + CORE_COLS + ", got: " + numCols);
        }

        int numPartitions = numRows >= 200_000L ? DEFAULT_PARTITIONS : 8;

        spark.conf().set("spark.hadoop.parquet.block.size", PARQUET_BLOCK_SIZE_BYTES);

        Dataset<Row> ids = spark.range(0L, numRows, 1L, numPartitions).toDF("id");

        Column bucket = pmod(col("id"), lit(100));
        Column eventType = when(bucket.lt(2), lit("click"))
                .when(bucket.lt(4), lit("purchase"))
                .when(bucket.equalTo(4), lit("refund"))
                .otherwise(lit("impression"));

        Column[] columns = new Column[numCols];
        columns[0] = col("id").alias("event_id");
        columns[1] = eventType.alias("event_type");
        columns[2] = pmod(hash(col("id"), lit(17)), lit(100_000)).cast(DataTypes.LongType).alias("user_id");
        columns[3] = concat(lit("region_"), pmod(hash(col("id"), lit(31)), lit(10))).alias("region");
        columns[4] = round(
                pmod(hash(col("id"), lit(47)), lit(10_000)).cast(DataTypes.DoubleType).divide(lit(100.0)),
                2
        ).alias("amount");
        columns[5] = lit(1_700_000_000L).plus(pmod(col("id"), lit(86_400))).cast(DataTypes.LongType).alias("event_ts");

        Column idStr = col("id").cast(DataTypes.StringType);
        for (int i = 0; i < numCols - CORE_COLS; i++) {
            String colName = String.format("payload_%02d", i);
            columns[CORE_COLS + i] = substring(
                    md5(concat_ws(":", idStr, lit(String.valueOf(i)))),
                    1,
                    PAYLOAD_LENGTH
            ).alias(colName);
        }

        Dataset<Row> events = ids.select(columns)
                .repartitionByRange(numPartitions, col("event_type"), col("event_id"))
                .sortWithinPartitions(col("event_type"), col("event_id"));

        events.write()
                .mode(SaveMode.Overwrite)
                .option("parquet.block.size", PARQUET_BLOCK_SIZE_BYTES)
                .parquet(outputPath);
    }
}
