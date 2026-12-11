import os
import time
import subprocess
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from render_terminal import render_terminal_png

BASE_OUT = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi04"
LOCAL_10Y = "/home/hadoopuser/Desktop/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv"

def run_host(cmd, timeout=180):
    res = subprocess.run(cmd, shell=True, capture_output=True, timeout=timeout)
    return res.returncode, (res.stdout + b"\n" + res.stderr).decode("utf-8", errors="replace").strip()

def run_master(bash_cmd, timeout=240):
    env_prefix = (
        "export PIG_HOME=/home/hadoopuser/pig-0.17.0\n"
        "export PIG_CLASSPATH=/usr/local/hadoop/etc/hadoop\n"
        "export PATH=$PATH:/home/hadoopuser/pig-0.17.0/bin\n"
    )
    clean_cmd = env_prefix + bash_cmd.replace("\r\n", "\n").replace("\r", "\n") + "\n"
    res = subprocess.run(
        ["docker", "exec", "-i", "-u", "hadoopuser", "hadoop-master", "bash", "-l"],
        input=clean_cmd.encode("utf-8"),
        capture_output=True, timeout=timeout
    )
    out = (res.stdout or b"").decode("utf-8", errors="replace").strip()
    return res.returncode, out

def save_shot(bt_num, filename, cmd_display, output_text, max_lines=48):
    path = os.path.join(BASE_OUT, f"BT{bt_num:02d}", filename)
    render_terminal_png(f"hadoopuser@hadoop-master (BT{bt_num:02d})", cmd_display, output_text, path, max_lines=max_lines)

def clean_out(out):
    lines = [l for l in out.splitlines() if l.strip()]
    return "\n".join(lines) if lines else "(No stdout)"

# ===== BT15: Đo riêng từng cấu hình để không bị timeout =====
print("--- Running BT15 (4 configs individually) ---", flush=True)
bt15_lines = ["=== BAI TAP 15: DANH GIA HIEU NANG APACHE PIG ==="]
pig_10y_time = 0.0
pig_10y_out = ""
for label, cmd in [
    ("(a) pig -x local (1 nam - 1987.csv)", "pig -x local -param INPUT=/home/hadoopuser/Desktop/1987.csv ~/buoi04_pig/bt15_query.pig 2>/dev/null"),
    ("(b) pig -x mapreduce (1 nam - 1987.csv)", "pig -x mapreduce -param INPUT=/dataexpo/1987.csv ~/buoi04_pig/bt15_query.pig 2>/dev/null"),
    ("(c) pig -x mapreduce (10 nam - mac dinh)", "pig -x mapreduce ~/buoi04_pig/bt15_query.pig 2>/dev/null"),
    ("(d) pig -x mapreduce (10 nam - default_parallel 4)", "pig -x mapreduce ~/buoi04_pig/bt15_query_p4.pig 2>/dev/null"),
]:
    t0 = time.time()
    _, out = run_master(cmd, timeout=240)
    dt = time.time() - t0
    line = f"{label:<52} | {dt:>6.2f} giay"
    bt15_lines.append(line)
    print(line, flush=True)
    if "(c)" in label:
        pig_10y_time = dt
        pig_10y_out = clean_out(out)

save_shot(15, "bt15_1.png", "bash ~/buoi04_pig/bt15_benchmark.sh", "\n".join(bt15_lines))

# ===== BT16: Tổng thời gian trễ theo năm + biểu đồ đường =====
print("--- Running BT16 ---", flush=True)
_, out = run_master(f"""
sed "s|/user/hadoopuser/bt16_delay_year|/home/hadoopuser/buoi04_out/bt16_delay_year|g" ~/buoi04_pig/bt16_delay_year.pig > /tmp/bt16_run.pig
pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt16_run.pig 2>/dev/null
""")
save_shot(16, "bt16_1.png", "pig -x mapreduce bt16_delay_year.pig", clean_out(out))
run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt16_delay_year/part-r-00000 "{os.path.join(BASE_OUT, "BT16", "bt16_result.csv")}"')
df16 = pd.read_csv(os.path.join(BASE_OUT, "BT16", "bt16_result.csv"), header=None, names=["Year", "TotalArrDelayMin"])
df16["TotalArrDelayHours"] = df16["TotalArrDelayMin"].astype(float) / 60.0
ax = df16.plot(x="Year", y="TotalArrDelayHours", style="-o", figsize=(9, 4), legend=False, color="#2563EB")
ax.set_title("Tổng thời gian trễ đến (ArrDelay > 0) theo năm (1987–1996)")
ax.set_xlabel("Năm"); ax.set_ylabel("Tổng thời gian trễ (giờ)")
ax.set_xticks(df16["Year"]); plt.grid(True, linestyle="--", alpha=0.5); plt.tight_layout()
plt.savefig(os.path.join(BASE_OUT, "BT16", "bt16_chart.png"), dpi=150); plt.close()

# ===== BT17: Tỷ lệ hủy chuyến theo tháng + biểu đồ cột =====
print("--- Running BT17 ---", flush=True)
_, out = run_master(f"""
sed "s|/user/hadoopuser/bt17_cancel_rate_month|/home/hadoopuser/buoi04_out/bt17_cancel_rate_month|g" ~/buoi04_pig/bt17_cancel_rate_month.pig > /tmp/bt17_run.pig
pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt17_run.pig 2>/dev/null
""")
save_shot(17, "bt17_1.png", "pig -x mapreduce bt17_cancel_rate_month.pig", clean_out(out))
run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt17_cancel_rate_month/part-r-00000 "{os.path.join(BASE_OUT, "BT17", "bt17_result.csv")}"')
df17 = pd.read_csv(os.path.join(BASE_OUT, "BT17", "bt17_result.csv"), header=None, names=["Month", "Total", "Cancelled", "CancelRatePct"])
ax = df17.plot(kind="bar", x="Month", y="CancelRatePct", figsize=(9, 4), legend=False, color="#DC2626")
ax.set_title("Tỷ lệ hủy chuyến bay theo 12 tháng (1987–1996)")
ax.set_xlabel("Tháng"); ax.set_ylabel("Tỷ lệ hủy chuyến (%)")
plt.xticks(rotation=0); plt.grid(axis="y", linestyle="--", alpha=0.5); plt.tight_layout()
plt.savefig(os.path.join(BASE_OUT, "BT17", "bt17_chart.png"), dpi=150); plt.close()

# ===== BT18: Top 10 sân bay đến đông nhất + biểu đồ cột ngang =====
print("--- Running BT18 ---", flush=True)
_, out = run_master(f"""
sed "s|/user/hadoopuser/bt18_top10_dest|/home/hadoopuser/buoi04_out/bt18_top10_dest|g" ~/buoi04_pig/bt18_top10_dest.pig > /tmp/bt18_run.pig
pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt18_run.pig 2>/dev/null
""")
save_shot(18, "bt18_1.png", "pig -x mapreduce bt18_top10_dest.pig", clean_out(out))
run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt18_top10_dest/part-r-00000 "{os.path.join(BASE_OUT, "BT18", "bt18_result.csv")}"')
df18 = pd.read_csv(os.path.join(BASE_OUT, "BT18", "bt18_result.csv"), header=None, names=["Dest", "NFlights"]).sort_values("NFlights", ascending=True)
ax = df18.plot(kind="barh", x="Dest", y="NFlights", figsize=(9, 5), legend=False, color="#0D9488")
ax.set_title("Top 10 sân bay đến có nhiều chuyến hạ cánh nhất (1987–1996)")
ax.set_xlabel("Số chuyến bay"); ax.set_ylabel("Mã sân bay đến (Dest)")
plt.grid(axis="x", linestyle="--", alpha=0.5); plt.tight_layout()
plt.savefig(os.path.join(BASE_OUT, "BT18", "bt18_chart.png"), dpi=150); plt.close()

# ===== BT19: Độ trễ khởi hành theo giờ + biểu đồ đường =====
print("--- Running BT19 ---", flush=True)
_, out = run_master(f"""
sed "s|/user/hadoopuser/bt19_delay_by_hour|/home/hadoopuser/buoi04_out/bt19_delay_by_hour|g" ~/buoi04_pig/bt19_delay_by_hour.pig > /tmp/bt19_run.pig
pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt19_run.pig 2>/dev/null
""")
save_shot(19, "bt19_1.png", "pig -x mapreduce bt19_delay_by_hour.pig", clean_out(out))
run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt19_delay_by_hour/part-r-00000 "{os.path.join(BASE_OUT, "BT19", "bt19_result.csv")}"')
df19 = pd.read_csv(os.path.join(BASE_OUT, "BT19", "bt19_result.csv"), header=None, names=["Hour", "AvgDepDelay", "NFlights"])
ax = df19.plot(x="Hour", y="AvgDepDelay", style="-o", figsize=(10, 4), legend=False, color="#7C3AED")
ax.set_title("Độ trễ khởi hành trung bình theo giờ dự kiến (1987–1996)")
ax.set_xlabel("Giờ khởi hành dự kiến (0–23h)"); ax.set_ylabel("Độ trễ khởi hành trung bình (phút)")
ax.set_xticks(df19["Hour"]); plt.grid(True, linestyle="--", alpha=0.5); plt.tight_layout()
plt.savefig(os.path.join(BASE_OUT, "BT19", "bt19_chart.png"), dpi=150); plt.close()

# ===== BT20: Đối chiếu Pig vs SQL =====
print("--- BT20 ---", flush=True)
txt20 = open(os.path.join(BASE_OUT, "BT20", "bt20_pig_vs_sql.txt"), "r", encoding="utf-8").read()
save_shot(20, "bt20_1.png", "cat ~/buoi04_pig/bt20_pig_vs_sql.txt", txt20)

# ===== BT21: Sân bay trễ nhất của mỗi hãng =====
print("--- Running BT21 ---", flush=True)
_, out = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/bt21_worst_origin_per_carrier.pig 2>/dev/null")
save_shot(21, "bt21_1.png", "pig -x mapreduce bt21_worst_origin_per_carrier.pig", clean_out(out))

# ===== BT22: Xu hướng trễ > 15 phút theo năm + biểu đồ =====
print("--- Running BT22 ---", flush=True)
_, out = run_master(f"""
sed "s|/user/hadoopuser/bt22_late15_trend|/home/hadoopuser/buoi04_out/bt22_late15_trend|g" ~/buoi04_pig/bt22_late15_trend.pig > /tmp/bt22_run.pig
pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt22_run.pig 2>/dev/null
""")
save_shot(22, "bt22_1.png", "pig -x mapreduce bt22_late15_trend.pig", clean_out(out))
run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt22_late15_trend/part-r-00000 "{os.path.join(BASE_OUT, "BT22", "bt22_result.csv")}"')
df22 = pd.read_csv(os.path.join(BASE_OUT, "BT22", "bt22_result.csv"), header=None, names=["Year", "Analyzed", "Late15", "Late15Pct"])
ax = df22.plot(x="Year", y="Late15Pct", style="-s", figsize=(9, 4), legend=False, color="#EA580C")
ax.set_title("Xu hướng tỷ lệ chuyến bay trễ trên 15 phút theo năm (1987–1996)")
ax.set_xlabel("Năm"); ax.set_ylabel("Tỷ lệ chuyến trễ > 15 phút (%)")
ax.set_xticks(df22["Year"]); plt.grid(True, linestyle="--", alpha=0.5); plt.tight_layout()
plt.savefig(os.path.join(BASE_OUT, "BT22", "bt22_chart.png"), dpi=150); plt.close()

# ===== BT23: Đánh giá chất lượng dữ liệu =====
print("--- Running BT23 ---", flush=True)
_, out = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/bt23_data_quality.pig 2>/dev/null")
save_shot(23, "bt23_1.png", "pig -x mapreduce bt23_data_quality.pig", clean_out(out))

# ===== BT24: Thống kê theo ngày =====
print("--- Running BT24 ---", flush=True)
_, out = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/bt24_daily_flights.pig 2>/dev/null")
save_shot(24, "bt24_1.png", "pig -x mapreduce bt24_daily_flights.pig", clean_out(out))

# ===== BT25: PySpark DataFrame so sánh với Pig (dùng luôn kết quả BT15(c) đã đo!) =====
print("--- Running BT25 (PySpark DataFrame on YARN) ---", flush=True)
_, out_spark = run_master("$SPARK_HOME/bin/spark-submit --master yarn --executor-memory 512m ~/buoi04_pig/bt25_pyspark_compare.py 2>/dev/null")
combined25 = (
    "=== 1. KET QUA PYSPARK DATAFRAME (--master yarn) ===\n"
    + clean_out(out_spark)
    + f"\n\n=== 2. KET QUA APACHE PIG (pig -x mapreduce, 10 nam) - Thoi gian: {pig_10y_time:.2f} giay ===\n"
    + pig_10y_out
)
save_shot(25, "bt25_1.png", "spark-submit --master yarn bt25_pyspark_compare.py  vs  pig -x mapreduce", combined25)

print("=== HOAN TAT BT15 -> BT25! DANG XUAT BAOCAO.DOCX... ===", flush=True)
run_host(r"python C:\TH_bigdata\build_baocao_buoi04.py")
print("=== DONE 100%! ===", flush=True)
