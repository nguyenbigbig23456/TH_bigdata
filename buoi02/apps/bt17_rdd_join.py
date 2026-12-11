from pyspark.sql import SparkSession

# Bài tập 17: Phép nối (join & leftOuterJoin) trên RDD
spark = SparkSession.builder.appName("BT17_RDD_Join").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
sc = spark.sparkContext

# RDD sinh viên: (ma_sv, ten_sv) - SV05 chưa có điểm
students_rdd = sc.parallelize([
    ("SV01", "Nguyen Van An"),
    ("SV02", "Tran Thi Binh"),
    ("SV03", "Le Van Chi"),
    ("SV04", "Pham Thi Dung"),
    ("SV05", "Hoang Van Em")
])

# RDD điểm: (ma_sv, (mon, diem))
scores_rdd = sc.parallelize([
    ("SV01", ("BigData", 8.5)),
    ("SV01", ("AI", 9.0)),
    ("SV02", ("BigData", 7.5)),
    ("SV02", ("AI", 8.5)),
    ("SV03", ("BigData", 9.5)),
    ("SV04", ("BigData", 6.5)),
    ("SV04", ("AI", 7.5))
])

# Tính điểm trung bình theo từng mã sinh viên: (ma_sv, avg_score)
avg_scores_rdd = (
    scores_rdd.mapValues(lambda x: (x[1], 1))
              .reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1]))
              .mapValues(lambda x: round(x[0] / x[1], 2))
)

# 1. Dùng join() (Inner Join - mất SV05 chưa có điểm)
joined = students_rdd.join(avg_scores_rdd).sortBy(lambda x: x[1][1], ascending=False)
print("=== KẾT QUẢ DÙNG join() (XẾP HẠNG GIẢM DẦN) ===")
for rank, (ma, (ten, tb)) in enumerate(joined.collect(), 1):
    print(f"  Hạng {rank}: {ma} - {ten:<16} | Điểm TB: {tb}")

# 2. Dùng leftOuterJoin() (Giữ lại cả SV05 với giá trị None -> xử lý thành 'Chưa có điểm')
left_joined = students_rdd.leftOuterJoin(avg_scores_rdd).sortBy(
    lambda x: x[1][1] if x[1][1] is not None else -1, ascending=False
)
print("\n=== KẾT QUẢ DÙNG leftOuterJoin() (XỬ LÝ SV CHƯA CÓ ĐIỂM) ===")
for ma, (ten, tb) in left_joined.collect():
    tb_str = f"{tb:.2f}" if tb is not None else "Chưa có điểm (None)"
    print(f"  {ma} - {ten:<16} | Điểm TB: {tb_str}")

spark.stop()
