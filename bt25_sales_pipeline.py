import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum, round as spark_round, desc

def main():
    spark = SparkSession.builder \
        .appName("Homework_BT25_SalesAnalysis") \
        .getOrCreate()

    # Nhận đường dẫn input từ argument hoặc mặc định
    input_file = sys.argv[1] if len(sys.argv) > 1 else "/data/sales_100.csv"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "/data/sales_results"

    print(f"--> [BT25] Đang đọc dữ liệu từ: {input_file}")

    # 1. Đọc dữ liệu từ file CSV
    df_raw = spark.read.option("header", True).option("inferSchema", True).csv(input_file)
    print("--> 5 dòng dữ liệu thô ban đầu:")
    df_raw.show(5, truncate=False)
    print(f"Tổng số dòng ban đầu: {df_raw.count()}")

    # 2. Kiểm tra và làm sạch dữ liệu không hợp lệ
    # - Loại bỏ các dòng null ở customer_name, product_name
    # - Loại bỏ các dòng quantity <= 0 hoặc unit_price <= 0
    df_clean = df_raw.filter(
        (col("customer_name").isNotNull()) & (col("customer_name") != "") &
        (col("product_name").isNotNull()) & (col("product_name") != "") &
        (col("quantity") > 0) &
        (col("unit_price") > 0)
    )

    valid_count = df_clean.count()
    print(f"--> Tổng số dòng sau khi làm sạch: {valid_count} (Loại bỏ {df_raw.count() - valid_count} dòng lỗi)")

    # 3. Tính cột revenue = quantity * unit_price
    df_revenue = df_clean.withColumn("revenue", col("quantity") * col("unit_price"))
    print("\n--> Dữ liệu có thêm cột revenue:")
    df_revenue.select("order_id", "customer_name", "product_name", "quantity", "unit_price", "revenue").show(5)

    # 4. Thống kê doanh thu theo từng sản phẩm
    prod_rev = df_revenue.groupBy("product_name") \
        .agg(
            spark_sum("quantity").alias("total_quantity"),
            spark_sum("revenue").alias("total_revenue")
        ).orderBy(col("total_revenue").desc())

    print("\n=== BẢNG DOANH THU THEO SẢN PHẨM ===")
    prod_rev.show(truncate=False)

    # 5. Thống kê doanh thu theo danh mục
    cat_rev = df_revenue.groupBy("category") \
        .agg(
            spark_sum("quantity").alias("total_quantity"),
            spark_sum("revenue").alias("total_revenue")
        ).orderBy(col("total_revenue").desc())

    print("\n=== BẢNG DOANH THU THEO DANH MỤC ===")
    cat_rev.show(truncate=False)

    # 6. Xác định sản phẩm bán chạy nhất (theo tổng doanh thu)
    best_seller = prod_rev.first()
    print(f"\n★ SẢN PHẨM BÁN CHẠY NHẤT:")
    print(f"  Tên: {best_seller['product_name']}")
    print(f"  Số lượng bán: {best_seller['total_quantity']}")
    print(f"  Doanh thu: {best_seller['total_revenue']:,} VNĐ")

    # 7. Tính tổng doanh thu toàn bộ cửa hàng
    total_store_revenue = df_revenue.select(spark_sum("revenue")).collect()[0][0]
    print(f"\n★ TỔNG DOANH THU CỬA HÀNG: {total_store_revenue:,} VNĐ")

    # 8. Mở rộng: So sánh tính tổng doanh thu bằng RDD
    rdd = df_clean.rdd
    rdd_total = rdd.map(lambda row: row['quantity'] * row['unit_price']).sum()
    print(f"\n[Kiểm chứng RDD API] Tổng doanh thu qua RDD: {int(rdd_total):,} VNĐ")

    # 9. Lưu các kết quả ra file CSV
    print(f"\n--> Đang lưu kết quả vào thư mục: {output_dir}")
    prod_rev.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{output_dir}/by_product")
    cat_rev.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{output_dir}/by_category")
    print("--> Đã xuất kết quả thành công!")

    spark.stop()

if __name__ == "__main__":
    main()
