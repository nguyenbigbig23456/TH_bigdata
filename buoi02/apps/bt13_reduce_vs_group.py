import random
import time
from pyspark.sql import SparkSession

# Bài tập 13: So sánh reduceByKey và groupByKey trên 1 triệu cặp (khóa ngẫu nhiên 0..99, giá trị)
spark = SparkSession.builder.appName("BT13_ReduceVsGroup").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

random.seed(42)
N = 1_000_000
data = [(random.randint(0, 99), random.randint(1, 10)) for _ in range(N)]
rdd = spark.sparkContext.parallelize(data, 8).cache()
rdd.count()  # nạp sẵn vào bộ nhớ để đo công bằng

t1 = time.time()
res_reduce = rdd.reduceByKey(lambda a, b: a + b).collect()
dt_reduce = time.time() - t1

t2 = time.time()
res_group = rdd.groupByKey().mapValues(sum).collect()
dt_group = time.time() - t2

print("=== BÀI TẬP 13: SO SÁNH reduceByKey VÀ groupByKey ===")
print(f"reduceByKey thời gian          : {dt_reduce:.3f} giây (số khóa: {len(res_reduce)})")
print(f"groupByKey().mapValues(sum)    : {dt_group:.3f} giây (số khóa: {len(res_group)})")
print("Kết quả 2 cách giống nhau?     :", sorted(res_reduce) == sorted(res_group))

print("\n--> MỞ http://localhost:4040 -> tab Stages để xem cột Shuffle Write của 2 job và chụp bt13_2.png!")
input("--> Nhấn Enter sau khi chụp ảnh xong để kết thúc...")
spark.stop()
