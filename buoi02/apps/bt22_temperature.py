import csv
import os
import random
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Bài tập 22: Sinh 100.000 dòng temperature.csv và thống kê đồng thời min, max, avg bằng aggregateByKey
csv_path = "/data/temperature.csv"
cities = ["HaNoi", "HCM", "DaNang", "HaiPhong", "CanTho", "Hue", "NhaTrang", "DaLat", "VungTau", "BienHoa"]

random.seed(42)
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["city", "temp"])
    for _ in range(100_000):
        writer.writerow([random.choice(cities), round(random.uniform(15.0, 40.0), 2)])
print(f"--> Đã sinh 100.000 dòng dữ liệu tại {csv_path}")

spark = SparkSession.builder.appName("BT22_AggregateByKey").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# 1. Cách 1: Dùng RDD aggregateByKey trong MỘT lần duyệt duy nhất
# Trạng thái tích lũy (acc): (min_temp, max_temp, sum_temp, count)
raw_rdd = spark.sparkContext.textFile("file://" + csv_path)
header = raw_rdd.first()
pair_rdd = (
    raw_rdd.filter(lambda line: line != header)
           .map(lambda line: line.split(","))
           .map(lambda p: (p[0], float(p[1])))
)

zero_val = (float("inf"), float("-inf"), 0.0, 0)
seq_op = lambda acc, v: (min(acc[0], v), max(acc[1], v), acc[2] + v, acc[3] + 1)
comb_op = lambda a, b: (min(a[0], b[0]), max(a[1], b[1]), a[2] + b[2], a[3] + b[3])

rdd_res = (
    pair_rdd.aggregateByKey(zero_val, seq_op, comb_op)
            .mapValues(lambda a: (round(a[0], 2), round(a[1], 2), round(a[2] / a[3], 2)))
            .sortByKey()
            .collect()
)

print("\n=== KẾT QUẢ BẰNG RDD aggregateByKey (1 LẦN DUYỆT) ===")
print(f"{'Thành phố':<12} | {'Min':<8} | {'Max':<8} | {'Trung bình':<10}")
print("-" * 46)
for city, (mn, mx, avg) in rdd_res:
    print(f"{city:<12} | {mn:<8} | {mx:<8} | {avg:<10}")

# 2. Cách 2: Đối chiếu với DataFrame groupBy().agg()
print("\n=== ĐỐI CHIẾU BẰNG DATAFRAME API groupBy().agg() ===")
df = spark.read.csv("file://" + csv_path, header=True, inferSchema=True)
(df.groupBy("city")
   .agg(
       F.round(F.min("temp"), 2).alias("min_temp"),
       F.round(F.max("temp"), 2).alias("max_temp"),
       F.round(F.avg("temp"), 2).alias("avg_temp")
   )
   .orderBy("city")
   .show())

spark.stop()
