import time
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.master("local[*]").appName("VD4_Parquet").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

big = (
    spark.range(0, 2_000_000)
         .withColumn(
             "major",
             F.element_at(F.array(F.lit("IT"), F.lit("Data"), F.lit("AI")), (F.col("id") % 3 + 1).cast("int"))
         )
         .withColumn("score", F.round(F.rand(seed=42) * 10, 1))
)

print("Đang ghi dữ liệu ra CSV và Parquet (2 triệu dòng)...")
big.write.mode("overwrite").csv("file:///tmp/big_csv", header=True)
big.write.mode("overwrite").parquet("file:///tmp/big_parquet")

print("=== TRUY VẤN TỪ FILE PARQUET ===")
t = time.time()
(spark.read.parquet("file:///tmp/big_parquet")
      .filter("major = 'AI'")
      .groupBy("major")
      .avg("score")
      .show())
print("Thời gian đọc Parquet:", round(time.time() - t, 2), "giây")

spark.stop()
