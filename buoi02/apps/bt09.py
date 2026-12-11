import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col

# 1. Tạo file dữ liệu ~50 MB nếu chưa có
big_file = "/data/big_text_50mb.txt"
if not os.path.exists(big_file):
    print("Đang tạo tệp văn bản khoảng 50 MB tại /data/big_text_50mb.txt ...")
    sample_line = "Apache Spark xu ly du lieu lon rat nhanh va manh me tren cum Standalone Master Worker\n"
    # ~86 bytes/dòng -> 610.000 dòng ~ 52 MB
    with open(big_file, "w", encoding="utf-8") as f:
        f.write(sample_line * 610_000)
    print(f"Đã tạo xong! Kích thước: {os.path.getsize(big_file) / (1024*1024):.2f} MB")

spark = SparkSession.builder.appName("BT09_SparkUI_50MB").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.text("file://" + big_file)
wc = (
    df.select(explode(split(lower(col("value")), r"[^\p{L}\p{N}]+")).alias("word"))
      .filter(col("word") != "")
      .groupBy("word")
      .count()
      .orderBy(col("count").desc())
)
wc.show(10)

print("\n--> MỞ TRÌNH DUYỆT: http://localhost:4040")
print("--> Chụp ảnh tab Jobs (bt09_1.png) và tab Stages (bt09_2.png)!")
input("--> Sau khi chụp xong, nhấn Enter để kết thúc...")
spark.stop()
