import glob
import os
import pandas as pd
import matplotlib.pyplot as plt

# Bài 6 (Mục 5): Đọc kết quả Pig đã tải về và vẽ biểu đồ cho Bài 1, 3, 4, 5
def read_pig_dir(folder, cols):
    files = glob.glob(os.path.join(folder, "part*"))
    if not files:
        print(f"Khong tim thay file part* trong {folder}")
        return None
    df = pd.concat([pd.read_csv(f, header=None) for f in files], ignore_index=True)
    df.columns = cols
    return df

# 1. Biểu đồ đường: Tổng thời gian trễ theo tháng (Bài 1)
df1 = read_pig_dir("bai1_month_delay", ["Month", "ArrDelay", "DepDelay"])
if df1 is not None:
    df1 = df1.sort_values("Month")
    df1["ArrDelay"] = df1["ArrDelay"].astype(float) / 60.0
    df1["DepDelay"] = df1["DepDelay"].astype(float) / 60.0
    ax = df1.plot(x="Month", y=["ArrDelay", "DepDelay"], style="-o", figsize=(10, 4), xticks=range(1, 13))
    ax.set_title("Tổng thời gian trễ theo tháng (1987–1996)")
    ax.set_xlabel("Tháng")
    ax.set_ylabel("Tổng thời gian trễ (giờ)")
    ax.legend(["Trễ đến", "Trễ khởi hành"])
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai1_month_delay.png", dpi=150)
    plt.close()

# 2. Biểu đồ cột: Top 5 hãng có ArrDelay trung bình thấp nhất (Bài 3)
df3 = read_pig_dir("bai3_best5_carrier", ["Carrier", "AvgArr", "NFlights"])
if df3 is not None:
    ax = df3.plot(kind="bar", x="Carrier", y="AvgArr", figsize=(8, 4), legend=False, color="#2563EB")
    ax.set_title("Top 5 hãng hàng không có độ trễ đến trung bình thấp nhất")
    ax.set_xlabel("Mã hãng hàng không")
    ax.set_ylabel("Độ trễ trung bình (phút)")
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai3_best5_carrier.png", dpi=150)
    plt.close()

# 3. Biểu đồ cột ngang: Top 10 sân bay xuất phát tổng ArrDelay cao nhất (Bài 4)
df4 = read_pig_dir("bai4_top10_origin", ["Origin", "TotArrDelay", "NLate"])
if df4 is not None:
    df4["TotArrHours"] = df4["TotArrDelay"].astype(float) / 60.0
    df4 = df4.sort_values("TotArrHours", ascending=True)
    ax = df4.plot(kind="barh", x="Origin", y="TotArrHours", figsize=(9, 5), legend=False, color="#EA580C")
    ax.set_title("Top 10 sân bay xuất phát có tổng thời gian trễ đến cao nhất")
    ax.set_xlabel("Tổng thời gian trễ đến (giờ)")
    ax.set_ylabel("Sân bay xuất phát")
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai4_top10_origin.png", dpi=150)
    plt.close()

# 4. Biểu đồ đường: Tỷ lệ chuyến bay bị trễ theo tháng (Bài 5)
df5 = read_pig_dir("bai5_month_delay_rate", ["Month", "NFlights", "DelayPct"])
if df5 is not None:
    df5 = df5.sort_values("Month")
    ax = df5.plot(x="Month", y="DelayPct", style="-s", figsize=(10, 4), xticks=range(1, 13), legend=False, color="#16A34A")
    ax.set_title("Tỷ lệ chuyến bay bị trễ theo tháng (1987–1996)")
    ax.set_xlabel("Tháng")
    ax.set_ylabel("Tỷ lệ chuyến trễ (%)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai5_month_delay_rate.png", dpi=150)
    plt.close()

print("Da ve xong cac bieu do Bai 6!")
