import time
from pyspark.sql import SparkSession

# Bài tập 12: Ảnh hưởng của số luồng và số phân vùng (cộng 10 triệu số, chạy 3 lần lấy trung bình)
masters = ["local[1]", "local[2]", "local[*]", "spark://spark-master:7077"]
partitions_list = [1, 2, 4, 8]
N = 10_000_000

print("=== BÀI TẬP 12: ĐO THỜI GIAN CỘNG 10 TRIỆU SỐ ===")
print(f"{'Master':<28} | {'P=1 (s)':<9} | {'P=2 (s)':<9} | {'P=4 (s)':<9} | {'P=8 (s)':<9}")
print("-" * 76)

for m in masters:
    spark = SparkSession.builder.master(m).appName(f"BT12_{m}").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    avgs = []
    for p in partitions_list:
        times = []
        for _ in range(3):
            t0 = time.time()
            rdd = spark.sparkContext.parallelize(range(1, N + 1), p)
            _ = rdd.sum()
            times.append(time.time() - t0)
        avgs.append(sum(times) / len(times))
    print(f"{m:<28} | {avgs[0]:<9.3f} | {avgs[1]:<9.3f} | {avgs[2]:<9.3f} | {avgs[3]:<9.3f}")
    spark.stop()
