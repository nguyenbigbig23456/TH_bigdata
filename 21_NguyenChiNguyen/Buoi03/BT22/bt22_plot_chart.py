import matplotlib.pyplot as plt

# Bài tập 22 - Buổi 03: Script vẽ biểu đồ đường hiệu năng theo số Worker (1, 2, 3)
# Sau khi đo thực tế 3 lần mỗi tổ hợp, điền số liệu trung bình (giây) vào 3 mảng dưới rồi chạy: python bt22_plot_chart.py

workers = [1, 2, 3]
time_50mb = [11.2, 8.4, 7.1]     # Thay bằng số liệu đo thực tế của bạn
time_200mb = [24.5, 16.2, 12.8]  # Thay bằng số liệu đo thực tế của bạn
time_500mb = [52.0, 31.5, 23.4]  # Thay bằng số liệu đo thực tế của bạn

plt.figure(figsize=(8, 5))
plt.plot(workers, time_50mb, marker="o", linewidth=2, label="50 MB")
plt.plot(workers, time_200mb, marker="s", linewidth=2, label="200 MB")
plt.plot(workers, time_500mb, marker="^", linewidth=2, label="500 MB")

plt.title("Thời gian chạy WordCount theo số Worker và kích thước dữ liệu")
plt.xlabel("Số lượng Worker")
plt.ylabel("Thời gian trung bình (giây)")
plt.xticks(workers)
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend()
plt.tight_layout()
plt.savefig("bt22_chart.png", dpi=150)
print("Đã xuất biểu đồ đường ra file bt22_chart.png!")
