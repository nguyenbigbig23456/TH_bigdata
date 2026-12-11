import time
from pyspark.sql import SparkSession
from pyspark import StorageLevel

spark = SparkSession.builder.appName("BT10_CacheVsDisk").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

rdd = spark.sparkContext.parallelize(range(1, 5_000_001), 8)

print("=== PHẦN 1: DÙNG cache() (MEMORY_ONLY) ===")
sq_mem = rdd.map(lambda x: x * x)
t = time.time(); sq_mem.sum(); t1_m = round(time.time() - t, 2)
sq_mem.cache()
t = time.time(); sq_mem.sum(); t2_m = round(time.time() - t, 2)
t = time.time(); sq_mem.sum(); t3_m = round(time.time() - t, 2)
print(f"Lần 1 (chưa cache): {t1_m}s | Lần 2 (nạp cache): {t2_m}s | Lần 3 (đọc từ cache): {t3_m}s")

print("\n--> MỞ http://localhost:4040 -> tab Storage để chụp ảnh (bt10_2.png) thấy Fraction Cached 100%!")
input("--> Nhấn Enter để tiếp tục đo DISK_ONLY...")
sq_mem.unpersist()

print("\n=== PHẦN 2: DÙNG persist(StorageLevel.DISK_ONLY) ===")
sq_disk = rdd.map(lambda x: x * x)
t = time.time(); sq_disk.sum(); t1_d = round(time.time() - t, 2)
sq_disk.persist(StorageLevel.DISK_ONLY)
t = time.time(); sq_disk.sum(); t2_d = round(time.time() - t, 2)
t = time.time(); sq_disk.sum(); t3_d = round(time.time() - t, 2)
print(f"Lần 1 (chưa persist): {t1_d}s | Lần 2 (ghi đĩa): {t2_d}s | Lần 3 (đọc từ đĩa): {t3_d}s")
sq_disk.unpersist()

print("\n=== BẢNG TỔNG HỢP ===")
print(f"{'Chế độ':<15} | {'Lần 1 (s)':<10} | {'Lần 2 (s)':<10} | {'Lần 3 (s)':<10}")
print("-" * 53)
print(f"{'cache()':<15} | {t1_m:<10} | {t2_m:<10} | {t3_m:<10}")
print(f"{'DISK_ONLY':<15} | {t1_d:<10} | {t2_d:<10} | {t3_d:<10}")

spark.stop()
