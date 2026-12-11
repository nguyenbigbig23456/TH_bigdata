import time
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("VD3_PartitionCache").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

rdd = spark.sparkContext.parallelize(range(1, 5_000_001), 8)
print("Số phân vùng:", rdd.getNumPartitions())
print("Số phần tử mỗi phân vùng:", rdd.glom().map(len).collect())

sq = rdd.map(lambda x: x * x)

t = time.time()
sq.sum()
print("Lần 1 (chưa cache):", round(time.time() - t, 2), "giây")

sq.cache()
t = time.time()
sq.sum()
print("Lần 2 (nạp cache):", round(time.time() - t, 2), "giây")

t = time.time()
sq.sum()
print("Lần 3 (đọc từ cache):", round(time.time() - t, 2), "giây")

print("\n--> Mở http://localhost:4040 -> tab Storage để xem và chụp ảnh!")
input("--> Nhấn Enter sau khi chụp ảnh xong để kết thúc chương trình...")

sq.unpersist()
spark.stop()
