import json

notebook = {
    'cells': [
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '# BÀI TẬP VỀ NHÀ: APACHE SPARK & PYSPARK (BÀI 18 - 22, 25)\n',
                '**Họ và tên sinh viên:** Nguyễn Chí Nguyên\n',
                '**Thư mục làm việc:** `C:\\TH_bigdata`\n',
                '---\n'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '## Khởi tạo SparkSession\n',
                'Cấu hình đường dẫn Python và khởi tạo phiên làm việc SparkSession.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                'import os, sys\n',
                'os.environ["PYSPARK_PYTHON"] = sys.executable\n',
                'os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable\n',
                'os.environ["HADOOP_HOME"] = "C:\\\\hadoop"\n',
                '\n',
                'from pyspark.sql import SparkSession\n',
                'from pyspark.sql.functions import col, explode, split, lower, regexp_replace, count as spark_count, sum as spark_sum, desc\n',
                'import time\n',
                'import re\n',
                'import glob\n',
                '\n',
                'spark = SparkSession.builder \\\n',
                '    .appName("Homework_PySpark_AllTasks") \\\n',
                '    .master("local[*]") \\\n',
                '    .getOrCreate()\n',
                '\n',
                'print("Spark Version:", spark.version)\n',
                'spark'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '---\n',
                '## BÀI TẬP 18: Xử lý danh sách từ bằng PySpark RDD\n',
                '**Mục tiêu:** Tách từ, chuyển về chữ thường, loại bỏ từ trùng lặp, đếm tổng số từ và số từ khác nhau, hiển thị từ theo thứ tự tăng dần.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                'data = [\n',
                '    "Python is easy to learn",\n',
                '    "Spark is powerful",\n',
                '    "Python supports data science",\n',
                '    "Spark supports big data",\n',
                '    "Big data with Python and Spark"\n',
                ']\n',
                '\n',
                '# 1. Tạo RDD từ dữ liệu\n',
                'rdd = spark.sparkContext.parallelize(data)\n',
                '\n',
                '# 2. Tách câu thành từng từ & 3. Chuyển về chữ thường\n',
                'words_rdd = rdd.flatMap(lambda line: [w.lower() for w in line.split()])\n',
                '\n',
                '# 5. Đếm tổng số từ sau khi tách\n',
                'total_words = words_rdd.count()\n',
                'print(f"1. Tổng số từ sau khi tách: {total_words}")\n',
                '\n',
                '# 4. Loại bỏ từ trùng lặp\n',
                'distinct_words_rdd = words_rdd.distinct()\n',
                '\n',
                '# 6. Đếm số từ khác nhau\n',
                'unique_words_count = distinct_words_rdd.count()\n',
                'print(f"2. Số từ khác nhau (unique): {unique_words_count}")\n',
                '\n',
                '# 7. Hiển thị danh sách các từ theo thứ tự tăng dần (A-Z)\n',
                'sorted_words = distinct_words_rdd.sortBy(lambda w: w, ascending=True).collect()\n',
                'print("\\n3. Danh sách từ theo thứ tự tăng dần (A-Z):")\n',
                'for idx, w in enumerate(sorted_words, 1):\n',
                '    print(f"   {idx:>2}. {w}")'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '---\n',
                '## BÀI TẬP 19: Đọc và thống kê dữ liệu sinh viên bằng DataFrame\n',
                '**File dữ liệu:** `student_scores.csv`\n',
                '**Yêu cầu:** Lọc điểm Toán >= 8, lọc lớp IT01, tạo cột average, sắp xếp giảm dần và lấy top 3.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                '# 1. Đọc file CSV bằng PySpark DataFrame\n',
                'df_students = spark.read.option("header", True).option("inferSchema", True).csv("student_scores.csv")\n',
                '\n',
                '# 2. Hiển thị toàn bộ dữ liệu\n',
                'print("=== TOÀN BỘ DỮ LIỆU SINH VIÊN ===")\n',
                'df_students.show()\n',
                '\n',
                '# 3. Lọc sinh viên có điểm Toán từ 8 trở lên\n',
                'print("=== SINH VIÊN CÓ TOÁN >= 8 ===")\n',
                'df_students.filter(col("math") >= 8).show()\n',
                '\n',
                '# 4. Lọc sinh viên thuộc lớp IT01\n',
                'print("=== SINH VIÊN LỚP IT01 ===")\n',
                'df_students.filter(col("class") == "IT01").show()\n',
                '\n',
                '# 5. Tạo cột average tính điểm trung bình (Toán + Tiếng Anh) / 2\n',
                'df_with_avg = df_students.withColumn("average", (col("math") + col("english")) / 2.0)\n',
                'print("=== DỮ LIỆU CÓ CỘT AVERAGE ===")\n',
                'df_with_avg.show()\n',
                '\n',
                '# 6. Sắp xếp sinh viên theo điểm trung bình giảm dần\n',
                'df_sorted = df_with_avg.orderBy(col("average").desc())\n',
                '\n',
                '# 7. Hiển thị 3 sinh viên có điểm trung bình cao nhất\n',
                'print("=== TOP 3 SINH VIÊN ĐIỂM TRUNG BÌNH CAO NHẤT ===")\n',
                'df_sorted.show(3)'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '---\n',
                '## BÀI TẬP 20: So sánh hiệu năng Python và PySpark\n',
                '**Mục tiêu:** Tính tổng các số từ 1 đến 5.000.000 qua 3 lần chạy, ghi nhận số liệu và phân tích.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                'N = 5_000_000\n',
                'python_times = []\n',
                'spark_times = []\n',
                '\n',
                'print(f"BẮT ĐẦU ĐO HIỆU NĂNG VỚI N = {N:,}:\\n")\n',
                '\n',
                'for run in range(1, 4):\n',
                '    # Đo Python thông thường\n',
                '    t1 = time.time()\n',
                '    res_py = sum(range(1, N + 1))\n',
                '    t2 = time.time()\n',
                '    dt_py = t2 - t1\n',
                '    python_times.append(dt_py)\n',
                '    \n',
                '    # Đo PySpark RDD\n',
                '    t3 = time.time()\n',
                '    rdd_nums = spark.sparkContext.parallelize(range(1, N + 1))\n',
                '    res_spark = rdd_nums.sum()\n',
                '    t4 = time.time()\n',
                '    dt_spark = t4 - t3\n',
                '    spark_times.append(dt_spark)\n',
                '    \n',
                '    print(f"Lần {run}: Kết quả Python = {res_py} | PySpark = {res_spark}")\n',
                '    print(f"        Thời gian: Python = {dt_py:.4f}s | PySpark = {dt_spark:.4f}s\\n")\n',
                '\n',
                'avg_py = sum(python_times) / len(python_times)\n',
                'avg_spark = sum(spark_times) / len(spark_times)\n',
                '\n',
                'print("=" * 50)\n',
                'print(f"{\'Lần chạy\':<10} | {\'Python (giây)\':<15} | {\'PySpark (giây)\':<15}")\n',
                'print("-" * 50)\n',
                'for i in range(3):\n',
                '    print(f"{\'Lần \' + str(i+1):<10} | {python_times[i]:<15.4f} | {spark_times[i]:<15.4f}")\n',
                'print("-" * 50)\n',
                'print(f"{\'Trung bình\':<10} | {avg_py:<15.4f} | {avg_spark:<15.4f}")\n',
                'print("=" * 50)'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '---\n',
                '## BÀI TẬP 21: WordCount xử lý nhiều file dữ liệu\n',
                '**Thư mục dữ liệu:** `documents/*.txt` (5 file text)\n',
                '**Yêu cầu:** Đọc toàn bộ file, chuẩn hóa chữ thường, loại bỏ dấu câu, đếm từ và hiển thị Top 10 từ xuất hiện nhiều nhất.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                'import glob, re\n',
                '\n',
                '# 1. Đọc toàn bộ nội dung từ các file trong thư mục documents\n',
                'lines = []\n',
                'for filepath in glob.glob("documents/*.txt"):\n',
                '    with open(filepath, "r", encoding="utf-8") as f:\n',
                '        lines.extend(f.readlines())\n',
                '\n',
                '# 2. Tạo RDD từ danh sách các dòng văn bản\n',
                'docs_rdd = spark.sparkContext.parallelize(lines)\n',
                '\n',
                '# 3. Tách từ và loại bỏ dấu câu bằng regex\n',
                'words_clean_rdd = docs_rdd.flatMap(lambda line: re.findall(r"\\b[a-zA-Z0-9_]+\\b", line.lower()))\n',
                '\n',
                '# 4. Đếm tần suất bằng reduceByKey\n',
                'word_counts = words_clean_rdd.map(lambda w: (w, 1)).reduceByKey(lambda a, b: a + b)\n',
                '\n',
                '# 5. Sắp xếp giảm dần và lấy Top 10\n',
                'top10_words = word_counts.sortBy(lambda item: item[1], ascending=False).take(10)\n',
                '\n',
                'print("=== TOP 10 TỪ XUẤT HIỆN NHIỀU NHẤT TRONG 5 FILE ===")\n',
                'for rank, (w, count) in enumerate(top10_words, 1):\n',
                '    print(f"{rank:>2}. {w:<15} : {count} lần")'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '---\n',
                '## BÀI TẬP 22: Thống kê doanh thu bán hàng bằng DataFrame API\n',
                '**File dữ liệu:** `orders.csv`\n',
                '**Yêu cầu:** Tính revenue, tổng doanh thu theo khách, tổng số lượng bán, sản phẩm doanh thu cao nhất, khách hàng chi tiêu nhiều nhất, xuất CSV.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                '# 1. Đọc dữ liệu\n',
                'df_orders = spark.read.option("header", True).option("inferSchema", True).csv("orders.csv")\n',
                '\n',
                '# 2. Kiểm tra cấu trúc dữ liệu\n',
                'print("=== CẤU TRÚC BẢNG (SCHEMA) ===")\n',
                'df_orders.printSchema()\n',
                'df_orders.show()\n',
                '\n',
                '# 3. Tính doanh thu từng đơn hàng: revenue = quantity * price\n',
                'df_orders_rev = df_orders.withColumn("revenue", col("quantity") * col("price"))\n',
                'print("=== ĐƠN HÀNG KÈM DOANH THU ===")\n',
                'df_orders_rev.show()\n',
                '\n',
                '# 4. Tính tổng doanh thu theo khách hàng\n',
                'rev_by_customer = df_orders_rev.groupBy("customer") \\\n',
                '    .agg(spark_sum("revenue").alias("total_spending")) \\\n',
                '    .orderBy(col("total_spending").desc())\n',
                'print("=== TỔNG DOANH THU THEO KHÁCH HÀNG ===")\n',
                'rev_by_customer.show()\n',
                '\n',
                '# 5. Tính tổng số lượng sản phẩm đã bán\n',
                'total_qty = df_orders_rev.select(spark_sum("quantity")).collect()[0][0]\n',
                'print(f"--> Tổng số lượng sản phẩm đã bán: {total_qty}")\n',
                '\n',
                '# 6. Tìm sản phẩm có doanh thu cao nhất\n',
                'rev_by_product = df_orders_rev.groupBy("product") \\\n',
                '    .agg(spark_sum("revenue").alias("product_revenue")) \\\n',
                '    .orderBy(col("product_revenue").desc())\n',
                'best_prod = rev_by_product.first()\n',
                'print(f"--> Sản phẩm có doanh thu cao nhất: {best_prod[\'product\']} ({best_prod[\'product_revenue\']:,} VNĐ)")\n',
                '\n',
                '# 7. Tìm khách hàng có tổng giá trị mua hàng cao nhất\n',
                'top_customer = rev_by_customer.first()\n',
                'print(f"--> Khách hàng chi tiêu cao nhất: {top_customer[\'customer\']} ({top_customer[\'total_spending\']:,} VNĐ)")\n',
                '\n',
                '# 8. Lưu kết quả ra file CSV riêng biệt\n',
                'rev_by_customer.toPandas().to_csv("output_revenue_by_customer.csv", index=False)\n',
                'rev_by_product.toPandas().to_csv("output_revenue_by_product.csv", index=False)\n',
                'print("\\nĐã lưu kết quả thành công ra file \'output_revenue_by_customer.csv\' và \'output_revenue_by_product.csv\'!")'
            ]
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': [
                '---\n',
                '## BÀI TẬP 25: Hệ thống xử lý dữ liệu tổng hợp (100+ dòng)\n',
                '**File dữ liệu:** `sales_100.csv`\n',
                '**Thực hiện:** Đọc dữ liệu, làm sạch lỗi, tính revenue, thống kê theo sản phẩm, danh mục, best seller, tổng doanh thu toàn cửa hàng.'
            ]
        },
        {
            'cell_type': 'code',
            'execution_count': None,
            'metadata': {},
            'outputs': [],
            'source': [
                '# 1. Đọc file CSV\n',
                'df_sales = spark.read.option("header", True).option("inferSchema", True).csv("sales_100.csv")\n',
                'print(f"Số dòng ban đầu: {df_sales.count()}")\n',
                '\n',
                '# 4. Kiểm tra và xử lý dữ liệu không hợp lệ\n',
                'df_sales_clean = df_sales.filter(\n',
                '    (col("customer_name").isNotNull()) & (col("customer_name") != "") &\n',
                '    (col("product_name").isNotNull()) & (col("product_name") != "") &\n',
                '    (col("quantity") > 0) &\n',
                '    (col("unit_price") > 0)\n',
                ')\n',
                'print(f"Số dòng sau khi làm sạch: {df_sales_clean.count()}")\n',
                '\n',
                '# 5. Tính doanh thu từng đơn hàng: revenue = quantity * unit_price\n',
                'df_sales_rev = df_sales_clean.withColumn("revenue", col("quantity") * col("unit_price"))\n',
                'df_sales_rev.select("order_id", "customer_name", "product_name", "quantity", "unit_price", "revenue").show(5)\n',
                '\n',
                '# 6. Thống kê doanh thu theo sản phẩm\n',
                'by_prod = df_sales_rev.groupBy("product_name") \\\n',
                '    .agg(spark_sum("quantity").alias("total_qty"), spark_sum("revenue").alias("total_revenue")) \\\n',
                '    .orderBy(col("total_revenue").desc())\n',
                'print("=== DOANH THU THEO SẢN PHẨM ===")\n',
                'by_prod.show(5, truncate=False)\n',
                '\n',
                '# 7. Thống kê doanh thu theo danh mục\n',
                'by_cat = df_sales_rev.groupBy("category") \\\n',
                '    .agg(spark_sum("quantity").alias("total_qty"), spark_sum("revenue").alias("total_revenue")) \\\n',
                '    .orderBy(col("total_revenue").desc())\n',
                'print("=== DOANH THU THEO DANH MỤC ===")\n',
                'by_cat.show(truncate=False)\n',
                '\n',
                '# 8. Xác định sản phẩm bán chạy nhất\n',
                'best_selling = by_prod.first()\n',
                'print(f"★ Sản phẩm bán chạy nhất: {best_selling[\'product_name\']} (Doanh thu: {best_selling[\'total_revenue\']:,} VNĐ)")\n',
                '\n',
                '# 9. Tính tổng doanh thu toàn bộ cửa hàng\n',
                'store_rev = df_sales_rev.select(spark_sum("revenue")).collect()[0][0]\n',
                'print(f"★ Tổng doanh thu toàn cửa hàng: {store_rev:,} VNĐ")\n',
                '\n',
                '# 10. Lưu kết quả ra CSV\n',
                'by_prod.toPandas().to_csv("sales_by_product_out.csv", index=False)\n',
                'by_cat.toPandas().to_csv("sales_by_category_out.csv", index=False)\n',
                'print("\\nĐã xuất kết quả ra các file CSV thành công!")'
            ]
        }
    ],
    'metadata': {
        'language_info': {
            'name': 'python',
            'version': '3.11'
        }
    },
    'nbformat': 4,
    'nbformat_minor': 4
}

with open('c:/TH_bigdata/BaiTapVeNha_Spark.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2, ensure_ascii=False)

print('Updated BaiTapVeNha_Spark.ipynb with all fixes successfully!')
