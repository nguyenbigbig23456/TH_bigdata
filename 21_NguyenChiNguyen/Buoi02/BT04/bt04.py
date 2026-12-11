import statistics
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("BT04_ThongKeMoTa").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

scores = [3, 8, 1, 9, 4, 7, 10, 6]
rdd = spark.sparkContext.parallelize(scores)

# 1. Tính từng chỉ số bằng RDD
tong = rdd.sum()
nho_nhat = rdd.min()
lon_nhat = rdd.max()
trung_binh = rdd.mean()
do_lech_chuan = rdd.stdev()
so_pt_lon_hon_tb = rdd.filter(lambda x: x > trung_binh).count()

# 2. Tính bằng rdd.stats()
st = rdd.stats()

# 3. Tính bằng Python thuần
py_stdev = statistics.pstdev(scores)
py_mean = statistics.mean(scores)
py_gt_mean = sum(1 for x in scores if x > py_mean)

print("=== KẾT QUẢ BÀI TẬP 4: THỐNG KÊ MÔ TẢ ===")
print(f"{'Chỉ số':<22} | {'RDD riêng lẻ':<15} | {'rdd.stats()':<15} | {'Python thuần':<15}")
print("-" * 75)
print(f"{'Tổng (sum)':<22} | {tong:<15} | {st.sum():<15} | {sum(scores):<15}")
print(f"{'Nhỏ nhất (min)':<22} | {nho_nhat:<15} | {st.min():<15} | {min(scores):<15}")
print(f"{'Lớn nhất (max)':<22} | {lon_nhat:<15} | {st.max():<15} | {max(scores):<15}")
print(f"{'Trung bình (mean)':<22} | {trung_binh:<15.4f} | {st.mean():<15.4f} | {py_mean:<15.4f}")
print(f"{'Độ lệch chuẩn (stdev)':<22} | {do_lech_chuan:<15.4f} | {st.stdev():<15.4f} | {py_stdev:<15.4f}")
print(f"{'Số PT > trung bình':<22} | {so_pt_lon_hon_tb:<15} | {'-':<15} | {py_gt_mean:<15}")

spark.stop()
