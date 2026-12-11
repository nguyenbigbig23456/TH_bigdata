import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col

# Bài tập 18: Từ phổ biến trong văn bản tiếng Việt (>= 1.000 từ) và lọc Stop Words
vn_file = "/data/vn_text_1000.txt"

# Tự động sinh tệp văn bản tiếng Việt > 1.200 từ nếu chưa tồn tại
if not os.path.exists(vn_file):
    paragraphs = [
        "Apache Spark là một nền tảng xử lý dữ liệu lớn phân tán mã nguồn mở rất mạnh mẽ và được sử dụng rộng rãi trong các hệ thống hiện đại.",
        "Trong kiến trúc của Spark, nút Master chịu trách nhiệm quản lý tài nguyên và phân phối công việc cho các nút Worker thực thi song song.",
        "Dữ liệu lớn ngày nay được sinh ra liên tục từ các ứng dụng web, thiết bị cảm biến, mạng xã hội và hệ thống giao dịch thương mại điện tử.",
        "Spark SQL cho phép lập trình viên và nhà phân tích dữ liệu truy vấn bảng dữ liệu bằng ngôn ngữ SQL quen thuộc hoặc DataFrame API rất linh hoạt.",
        "Định dạng tệp Parquet lưu trữ dữ liệu theo cột, hỗ trợ nén hiệu quả và tối ưu hóa tốc độ đọc nhờ cơ chế đẩy điều kiện lọc và cắt tỉa cột.",
        "Bộ nhớ đệm cache giúp lưu trữ các tập dữ liệu trung gian trong RAM của các Executor để tái sử dụng nhanh chóng cho nhiều phép tính lặp lại.",
        "Việc chia phân vùng hợp lý giúp cân bằng tải giữa các CPU và giảm thiểu chi phí trao đổi dữ liệu qua mạng khi thực hiện các phép gom nhóm.",
        "Học máy với thư viện MLlib trên Spark giúp xây dựng các mô hình dự báo, phân loại và gợi ý sản phẩm ở quy mô hàng triệu bản ghi mỗi ngày."
    ]
    with open(vn_file, "w", encoding="utf-8") as f:
        for _ in range(6):  # 6 * 8 đoạn * ~27 từ ~ 1.300 từ
            for p in paragraphs:
                f.write(p + "\n")

spark = SparkSession.builder.appName("BT18_VietnameseStopWords").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.text("file://" + vn_file)
so_dong = df.count()

words_df = (
    df.select(explode(split(lower(col("value")), r"[^\p{L}\p{N}]+")).alias("word"))
      .filter(col("word") != "")
)
tong_tu = words_df.count()

print(f"Số dòng văn bản : {so_dong}")
print(f"Tổng số từ      : {tong_tu}")

print("\n=== TOP 10 TỪ PHỔ BIẾN TRƯỚC KHI LỌC STOP WORDS ===")
words_df.groupBy("word").count().orderBy(col("count").desc()).show(10)

stop_words = [
    "và", "của", "là", "các", "trong", "một", "cho", "từ", "với", "được",
    "để", "khi", "có", "rất", "ở", "nhờ", "hay", "hoặc", "trên", "nhiều",
    "bằng", "theo", "này", "đó", "những", "về", "ra", "vào", "lại", "giúp"
]

filtered_df = words_df.filter(~col("word").isin(stop_words))
print("=== TOP 10 TỪ PHỔ BIẾN SAU KHI LỌC STOP WORDS ===")
filtered_df.groupBy("word").count().orderBy(col("count").desc()).show(10)

spark.stop()
