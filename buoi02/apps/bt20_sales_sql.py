from pyspark.sql import SparkSession

# Bài tập 20: Truy vấn Spark SQL trên dữ liệu bán hàng (sales.csv) và lưu dạng Parquet
spark = SparkSession.builder.appName("BT20_SalesSQL").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.csv("/data/sales.csv", header=True, inferSchema=True)
df.createOrReplaceTempView("sales")

print("=== 1. DOANH THU THEO DANH MỤC ===")
q1 = spark.sql("""
    SELECT category,
           SUM(quantity) AS tong_so_luong,
           SUM(quantity * price) AS doanh_thu
    FROM sales
    GROUP BY category
    ORDER BY doanh_thu DESC
""")
q1.show()

print("=== 2. SẢN PHẨM CÓ DOANH THU CAO NHẤT MỖI DANH MỤC ===")
q2 = spark.sql("""
    WITH prod_rev AS (
        SELECT category, product, SUM(quantity * price) AS doanh_thu
        FROM sales
        GROUP BY category, product
    ),
    ranked AS (
        SELECT category, product, doanh_thu,
               RANK() OVER (PARTITION BY category ORDER BY doanh_thu DESC) AS rnk
        FROM prod_rev
    )
    SELECT category, product, doanh_thu
    FROM ranked
    WHERE rnk = 1
""")
q2.show()

print("=== 3. TỶ TRỌNG DOANH THU (%) CỦA TỪNG SẢN PHẨM ===")
q3 = spark.sql("""
    WITH prod_rev AS (
        SELECT product, SUM(quantity * price) AS doanh_thu
        FROM sales
        GROUP BY product
    ),
    total_rev AS (
        SELECT SUM(doanh_thu) AS tong_dt FROM prod_rev
    )
    SELECT p.product,
           p.doanh_thu,
           ROUND(p.doanh_thu * 100.0 / t.tong_dt, 2) AS ty_trong_phan_tram
    FROM prod_rev p CROSS JOIN total_rev t
    ORDER BY p.doanh_thu DESC
""")
q3.show()

# Lưu kết quả dạng Parquet
q3.write.mode("overwrite").parquet("/data/bt20_sales_parquet")
print("--> Đã lưu kết quả dạng Parquet tại /data/bt20_sales_parquet")

spark.stop()
