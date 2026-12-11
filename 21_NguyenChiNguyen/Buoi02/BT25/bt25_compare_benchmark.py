import time
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col

# Bài tập 25: Đo thời gian chạy Ví dụ 1 (3 lần lấy trung bình) để điền bảng so sánh báo cáo
spark = SparkSession.builder.appName("BT25_Benchmark_VD1").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

inp = "/data/text"
times = []

for run in range(1, 4):
    t0 = time.time()
    df = spark.read.text(inp)
    wc = (
        df.select(explode(split(lower(col("value")), r"[^\p{L}\p{N}]+")).alias("word"))
          .filter(col("word") != "")
          .groupBy("word")
          .count()
          .orderBy(col("count").desc())
    )
    wc.collect()
    dt = time.time() - t0
    times.append(dt)
    print(f"Lần {run}: {dt:.3f} giây")

print(f"--> Thời gian trung bình (3 lần): {sum(times)/len(times):.3f} giây")
spark.stop()
