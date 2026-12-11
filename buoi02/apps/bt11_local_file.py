import sys
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Bài tập 11: Thử nghiệm đọc tệp cục bộ trên cụm nhiều máy
# Cách chạy gây lỗi: truyền đường dẫn chỉ tồn tại trên Master (vd: file:///tmp/only_master/students.csv)
# Cách chạy sau khi khắc phục: truyền đường dẫn có trên mọi Worker (vd: file:///data/students.csv)

path = sys.argv[1] if len(sys.argv) > 1 else "file:///tmp/only_master/students.csv"
print(f"--> Đang đọc tệp từ: {path}")

spark = SparkSession.builder.appName("BT11_LocalFileOnCluster").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.csv(path, header=True, inferSchema=True)
(df.groupBy("major")
   .agg(F.count("*").alias("so_sv"), F.round(F.avg("score"), 2).alias("diem_tb"))
   .orderBy(F.desc("diem_tb"))
   .show())

spark.stop()
