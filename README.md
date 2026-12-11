# TH_bigdata — Thực hành Dữ liệu lớn (Big Data)

Kho lưu trữ toàn bộ mã nguồn, cấu hình Docker, dữ liệu mẫu, ảnh minh chứng và báo cáo thực hành môn **Dữ liệu lớn (Big Data)** của sinh viên **Nguyễn Chí Nguyên** (`21_NguyenChiNguyen`).

## Cấu trúc dự án

- **Buổi 01 — Apache Spark & Mô hình Master–Worker (Docker + PySpark + Jupyter):**
  - `spark-cluster/`: Cấu hình Docker Compose (1 Master + 2 Workers, `apache/spark:3.5.1`)
  - `BaiTapVeNha_Spark.ipynb`, `wordcount.py`, `wordcount_docker.py`, `bt25_sales_pipeline.py`
- **Buổi 02 — Spark Standalone & Spark SQL (`21_NguyenChiNguyen/Buoi02/`):**
  - Đầy đủ 25 bài tập `BT01`–`BT25`, mã nguồn, ảnh minh chứng và báo cáo `baocao.docx`
- **Buổi 03 — Cài đặt Hadoop, HDFS, YARN & Spark 3.5.3 trên Ubuntu Docker (`buoi03/`, `21_NguyenChiNguyen/Buoi03/`):**
  - Cụm 3 node Ubuntu 22.04 (`hadoop-master`, `hadoop-slave1`, `hadoop-slave2`)
  - Đầy đủ 25 bài tập `BT01`–`BT25` và báo cáo `baocao.docx`
- **Buổi 04 — Phân tích dữ liệu với Apache Pig 0.17.0 (`21_NguyenChiNguyen/Buoi04/`):**
  - Đầy đủ 25 bài tập `BT01`–`BT25`, biểu đồ phân tích và báo cáo `baocao.docx`
- **Buổi 05 — Phân tích & Phân loại sản phẩm Amazon Metadata với Spark MLlib (`21_NguyenChiNguyen/Buoi05/`):**
  - Pipeline tiền xử lý chống rò rỉ dữ liệu (`StringIndexer`, `OneHotEncoder`, `StandardScaler`, `Imputer`, `VectorAssembler`)
  - Huấn luyện và đánh giá Decision Tree, Random Forest, Logistic Regression, GBT (nhị phân), CrossValidator 3-fold, hồi quy dự đoán giá
  - Đầy đủ 25 bài tập `BT01`–`BT25`, biểu đồ và báo cáo `baocao.docx`
