import os
import time
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Bài tập 16: So sánh CSV và Parquet với 2 triệu và 10 triệu dòng
def dir_size_mb(path):
    total = 0
    for root, _, files in os.walk(path):
        for fn in files:
            total += os.path.getsize(os.path.join(root, fn))
    return total / (1024 * 1024)

spark = SparkSession.builder.master("local[*]").appName("BT16_CSV_vs_Parquet").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

for n_rows in [2_000_000, 10_000_000]:
    label = f"{n_rows // 1_000_000}M"
    csv_dir = f"/tmp/bt16_csv_{label}"
    pq_dir = f"/tmp/bt16_parquet_{label}"

    df = (
        spark.range(0, n_rows)
             .withColumn(
                 "major",
                 F.element_at(F.array(F.lit("IT"), F.lit("Data"), F.lit("AI")), (F.col("id") % 3 + 1).cast("int"))
             )
             .withColumn("score", F.round(F.rand(seed=42) * 10, 1))
    )

    df.write.mode("overwrite").csv("file://" + csv_dir, header=True)
    df.write.mode("overwrite").parquet("file://" + pq_dir)

    csv_mb = dir_size_mb(csv_dir)
    pq_mb = dir_size_mb(pq_dir)

    csv_times, pq_times = [], []
    for _ in range(3):
        t0 = time.time()
        spark.read.csv("file://" + csv_dir, header=True, inferSchema=True).groupBy("major").avg("score").collect()
        csv_times.append(time.time() - t0)

        t1 = time.time()
        spark.read.parquet("file://" + pq_dir).groupBy("major").avg("score").collect()
        pq_times.append(time.time() - t1)

    print(f"\n=== KẾT QUẢ VỚI {n_rows:,} DÒNG ===")
    print(f"  Dung lượng CSV     : {csv_mb:.2f} MB")
    print(f"  Dung lượng Parquet : {pq_mb:.2f} MB (nhỏ hơn {csv_mb / pq_mb:.2f} lần)")
    print(f"  Thời gian đọc CSV (3 lần)     : {[round(x, 2) for x in csv_times]} -> TB: {sum(csv_times)/3:.2f}s")
    print(f"  Thời gian đọc Parquet (3 lần) : {[round(x, 2) for x in pq_times]} -> TB: {sum(pq_times)/3:.2f}s")

spark.stop()
