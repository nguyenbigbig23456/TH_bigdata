from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("BT05_SparkSQL").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.csv("/data/students.csv", header=True, inferSchema=True)
df.createOrReplaceTempView("students")

print("=== (a) DANH SÁCH SINH VIÊN CÓ SCORE >= 8.5 (SQL) ===")
spark.sql("""
    SELECT name, age, major, score
    FROM students
    WHERE score >= 8.5
    ORDER BY score DESC
""").show()

print("=== (b) SỐ SINH VIÊN VÀ ĐIỂM TRUNG BÌNH THEO NGÀNH (SQL) ===")
spark.sql("""
    SELECT major, COUNT(*) AS so_sv, ROUND(AVG(score), 2) AS diem_tb
    FROM students
    GROUP BY major
    ORDER BY diem_tb DESC
""").show()

print("=== (c) SINH VIÊN CÓ ĐIỂM CAO NHẤT MỖI NGÀNH (SQL - RANK) ===")
spark.sql("""
    SELECT name, major, score
    FROM (
        SELECT name, major, score,
               RANK() OVER (PARTITION BY major ORDER BY score DESC) AS rnk
        FROM students
    ) t
    WHERE rnk = 1
    ORDER BY score DESC
""").show()

print("=== VIẾT LẠI CÂU (b) BẰNG DATAFRAME API ===")
(df.groupBy("major")
   .agg(F.count("*").alias("so_sv"), F.round(F.avg("score"), 2).alias("diem_tb"))
   .orderBy(F.desc("diem_tb"))
   .show())

spark.stop()
