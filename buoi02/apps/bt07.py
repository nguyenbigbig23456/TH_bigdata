from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("BT07_Partition").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
sc = spark.sparkContext

print("=== BÀI TẬP 7: TÌM HIỂU PHÂN VÙNG (PARTITION) ===")
for n in [4, 3, 7]:
    rdd = sc.parallelize(range(100), n)
    print(f"parallelize(range(100), {n}):")
    print("  - getNumPartitions():", rdd.getNumPartitions())
    print("  - Số phần tử mỗi phân vùng:", rdd.glom().map(len).collect())

rdd7 = sc.parallelize(range(100), 7)
r_rep = rdd7.repartition(2)
r_coa = rdd7.coalesce(2)

print("\nTừ 7 phân vùng -> repartition(2):")
print("  - getNumPartitions():", r_rep.getNumPartitions())
print("  - Số phần tử mỗi phân vùng:", r_rep.glom().map(len).collect())

print("\nTừ 7 phân vùng -> coalesce(2):")
print("  - getNumPartitions():", r_coa.getNumPartitions())
print("  - Số phần tử mỗi phân vùng:", r_coa.glom().map(len).collect())

spark.stop()
