from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("BT08_ChiaHet").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

rdd = spark.sparkContext.parallelize(range(1, 101))

# 1. PySpark RDD
c3_spark = rdd.filter(lambda x: x % 3 == 0).count()
c5_spark = rdd.filter(lambda x: x % 5 == 0).count()
c15_spark = rdd.filter(lambda x: x % 3 == 0 and x % 5 == 0).count()

# 2. Vòng lặp Python
c3_py = sum(1 for x in range(1, 101) if x % 3 == 0)
c5_py = sum(1 for x in range(1, 101) if x % 5 == 0)
c15_py = sum(1 for x in range(1, 101) if x % 3 == 0 and x % 5 == 0)

# 3. Công thức đếm bội số
c3_formula = 100 // 3
c5_formula = 100 // 5
c15_formula = 100 // 15

print("=== BÀI TẬP 8: ĐẾM PHẦN TỬ CHIA HẾT (1..100) ===")
print(f"{'Điều kiện':<22} | {'PySpark RDD':<12} | {'Vòng lặp Py':<12} | {'Công thức':<12}")
print("-" * 66)
print(f"{'Chia hết cho 3':<22} | {c3_spark:<12} | {c3_py:<12} | {c3_formula:<12}")
print(f"{'Chia hết cho 5':<22} | {c5_spark:<12} | {c5_py:<12} | {c5_formula:<12}")
print(f"{'Chia hết cho cả 3 & 5':<22} | {c15_spark:<12} | {c15_py:<12} | {c15_formula:<12}")

spark.stop()
