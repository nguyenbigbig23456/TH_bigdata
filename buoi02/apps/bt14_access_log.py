import sys
from pyspark.sql import SparkSession

# Bài tập 14: Phân tích tệp nhật ký truy cập web (access.log) bằng RDD
log_path = sys.argv[1] if len(sys.argv) > 1 else "/data/access.log"

spark = SparkSession.builder.appName("BT14_AccessLog").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

rdd = spark.sparkContext.textFile(log_path).filter(lambda line: line.strip() != "")
parsed = rdd.map(lambda line: line.split())  # [ip, timestamp, method, path, status]

total = parsed.count()

# (a) Đếm số yêu cầu theo mã trạng thái
by_status = parsed.map(lambda p: (p[4], 1)).reduceByKey(lambda a, b: a + b).sortByKey().collect()
print("=== (a) SỐ YÊU CẦU THEO MÃ TRẠNG THÁI HTTP ===")
for code, cnt in by_status:
    print(f"  HTTP {code}: {cnt} yêu cầu")

# (b) Tìm 5 địa chỉ IP gửi nhiều yêu cầu nhất
top5_ip = (
    parsed.map(lambda p: (p[0], 1))
          .reduceByKey(lambda a, b: a + b)
          .sortBy(lambda x: x[1], ascending=False)
          .take(5)
)
print("\n=== (b) TOP 5 ĐỊA CHỈ IP GỬI NHIỀU YÊU CẦU NHẤT ===")
for rank, (ip, cnt) in enumerate(top5_ip, 1):
    print(f"  {rank}. {ip:<15}: {cnt} yêu cầu")

# (c) Tỷ lệ phần trăm yêu cầu có mã 4xx hoặc 5xx
err_count = parsed.filter(lambda p: p[4].startswith("4") or p[4].startswith("5")).count()
err_rate = (err_count / total) * 100 if total > 0 else 0
print(f"\n=== (c) TỶ LỆ LỖI 4xx / 5xx ===")
print(f"  Số yêu cầu lỗi (4xx/5xx): {err_count}/{total} ({err_rate:.2f}%)")

spark.stop()
