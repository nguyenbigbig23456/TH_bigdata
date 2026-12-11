from pyspark.sql import SparkSession

# Bài tập 23: Kế hoạch thực thi (explain(True)) và Catalyst Optimizer trên CSV vs Parquet
spark = SparkSession.builder.master("local[*]").appName("BT23_CatalystExplain").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# Đọc lại 2 thư mục đã tạo từ Ví dụ 4 (/tmp/big_csv và /tmp/big_parquet)
csv_query = spark.read.csv("file:///tmp/big_csv", header=True, inferSchema=True).filter("major = 'AI'").groupBy("major").avg("score")
pq_query = spark.read.parquet("file:///tmp/big_parquet").filter("major = 'AI'").groupBy("major").avg("score")

print("=" * 60)
print("1. KẾ HOẠCH THỰC THI VỚI DỮ LIỆU CSV (Chú ý PushedFilters & ReadSchema)")
print("=" * 60)
csv_query.explain(True)

print("\n" + "=" * 60)
print("2. KẾ HOẠCH THỰC THI VỚI DỮ LIỆU PARQUET (Chú ý PushedFilters & ReadSchema)")
print("=" * 60)
pq_query.explain(True)

spark.stop()
