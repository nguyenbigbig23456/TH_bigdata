from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("VD2_SparkSQL").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

path = "/data/students.csv"
df = spark.read.csv(path, header=True, inferSchema=True)
df.printSchema()
df.createOrReplaceTempView("students")

print("=== KẾT QUẢ BẰNG SPARK SQL ===")
spark.sql("""
    SELECT major, COUNT(*) AS so_sv, ROUND(AVG(score), 2) AS diem_tb
    FROM students
    GROUP BY major
    ORDER BY diem_tb DESC
""").show()

print("=== KẾT QUẢ BẰNG DATAFRAME API ===")
(df.groupBy("major")
   .agg(F.count("*").alias("so_sv"), F.round(F.avg("score"), 2).alias("diem_tb"))
   .orderBy(F.desc("diem_tb"))
   .show())

spark.stop()
