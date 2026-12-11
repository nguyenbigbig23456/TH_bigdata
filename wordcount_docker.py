import re
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col, count as spark_count, regexp_replace

def main():
    # 1. Khởi tạo SparkSession kết nối tới cụm Spark
    spark = SparkSession.builder \
        .appName("Homework_WordCount_Docker") \
        .getOrCreate()

    input_path = "/data/documents/*.txt"
    print(f"--> Đang đọc dữ liệu từ: {input_path}")

    # ==========================================
    # PHẦN 1: WORDCOUNT BẰNG RDD API
    # ==========================================
    print("\n" + "="*50)
    print("PHẦN 1: WORDCOUNT SỬ DỤNG RDD API")
    print("="*50)

    # Đọc dữ liệu dạng text RDD
    rdd = spark.sparkContext.textFile(input_path)

    # Tách từ, chuẩn hóa chữ thường, lọc bỏ ký tự đặc biệt
    words_rdd = rdd.flatMap(lambda line: re.findall(r'\b[a-zA-Z0-9_]+\b', line.lower()))
    word_pairs = words_rdd.map(lambda word: (word, 1))
    counts_rdd = word_pairs.reduceByKey(lambda a, b: a + b)

    # Sắp xếp giảm dần theo số lần xuất hiện
    sorted_rdd = counts_rdd.sortBy(lambda x: x[1], ascending=False)
    
    print("Top 10 từ xuất hiện nhiều nhất (RDD):")
    for word, count in sorted_rdd.take(10):
        print(f"  {word:<20}: {count}")

    # ==========================================
    # PHẦN 2: WORDCOUNT BẰNG DATAFRAME API
    # ==========================================
    print("\n" + "="*50)
    print("PHẦN 2: WORDCOUNT SỬ DỤNG DATAFRAME API")
    print("="*50)

    df = spark.read.text(input_path)

    # Làm sạch dấu câu và tách từ
    cleaned_df = df.select(regexp_replace(lower(col("value")), r"[^a-zA-Z0-9\s]", "").alias("cleaned"))
    words_df = cleaned_df.select(explode(split(col("cleaned"), r"\s+")).alias("word"))
    filtered_df = words_df.filter(col("word") != "")

    wc_df = filtered_df.groupBy("word") \
        .agg(spark_count("*").alias("count")) \
        .orderBy(col("count").desc())

    print("Top 10 từ xuất hiện nhiều nhất (DataFrame):")
    wc_df.show(10, truncate=False)

    # ==========================================
    # PHẦN 3: LƯU KẾT QUẢ RA FILE CSV
    # ==========================================
    output_path = "/data/wordcount_homework_out"
    print(f"\n--> Đang lưu kết quả ra thư mục: {output_path}")
    wc_df.coalesce(1).write.mode("overwrite").option("header", True).csv(output_path)
    print(f"--> Đã lưu thành công kết quả ra: {output_path}")

    spark.stop()

if __name__ == "__main__":
    main()
