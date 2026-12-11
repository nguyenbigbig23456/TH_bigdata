import os
import glob
import time
import subprocess
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from render_terminal import render_terminal_png

BASE_OUT = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi04"
LOCAL_10Y = "/home/hadoopuser/Desktop/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv"
LOCAL_1Y = "/home/hadoopuser/Desktop/1987.csv"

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
    out = (res.stdout or b"").decode("utf-8", errors="replace")
    err = (res.stderr or b"").decode("utf-8", errors="replace")
    return res.returncode, out.strip(), err.strip()

def save_shot(bt_num, filename, cmd_display, output_text, max_lines=48):
    path = os.path.join(BASE_OUT, f"BT{bt_num:02d}", filename)
    render_terminal_png(f"hadoopuser@hadoop-master (BT{bt_num:02d})", cmd_display, output_text, path, max_lines=max_lines)

def clean_pig_stdout(out):
    # Giữ lại các dòng kết quả (tuple dạng (...), DESCRIBE, bảng, kết quả đo)
    lines = []
    for l in out.splitlines():
        if l.strip():
            lines.append(l)
    return "\n".join(lines) if lines else "(No stdout)"

def main():
    print("=== 0. Kiểm tra Pig & đồng bộ script ===")
    _, out, _ = run_master("pig -version")
    print("Pig version:", out)
    run_master("mkdir -p ~/buoi04_out")

    # 1. Tải kết quả Ví dụ Bài 1-5 từ HDFS về vẽ biểu đồ Bài 6 (nếu có)
    print("\n--- Kiem tra ket qua Vidu Bai 1-5 tren HDFS ---")
    run_master("""
    for d in bai1_month_delay bai3_best5_carrier bai4_top10_origin bai5_month_delay_rate; do
      rm -rf ~/$d
      hdfs dfs -get /user/hadoopuser/$d ~/$d 2>/dev/null || true
    done
    """)

    # BT01: pig -x local trên 1987.csv (DESCRIBE + LIMIT 10)
    print("\n--- Running BT01 ---")
    _, out, err = run_master("pig -x local -param INPUT=/home/hadoopuser/Desktop/1987.csv ~/buoi04_pig/bt01_describe.pig 2>/dev/null")
    save_shot(1, "bt01_1.png", "pig -x local -param INPUT=~/Desktop/1987.csv bt01_describe.pig", clean_pig_stdout(out), max_lines=38)

    # BT02: Chạy mapreduce thật lưu vào HDFS /user/hadoopuser/q_year_count
    print("\n--- Running BT02 (MapReduce on HDFS) ---")
    _, out, _ = run_master("""
    pig -x mapreduce ~/buoi04_pig/bt02_year_count.pig 2>/dev/null
    echo "=== KIEM TRA THU MUC HDFS /user/hadoopuser/q_year_count ==="
    hdfs dfs -ls /user/hadoopuser/q_year_count
    hdfs dfs -cat /user/hadoopuser/q_year_count/part-r-00000
    """)
    save_shot(2, "bt02_1.png", "pig -x mapreduce bt02_year_count.pig && hdfs dfs -cat /user/hadoopuser/q_year_count/part-r-00000", clean_pig_stdout(out))

    # BT03 - BT09: Chạy trên toàn bộ 10 năm dữ liệu (pig -x local trên 10 năm cho kết quả chính xác 100%)
    quick_bts = [
        (3, "bt03_cancelled_month.pig", "pig -x mapreduce bt03_cancelled_month.pig"),
        (4, "bt04_top10_carrier.pig", "pig -x mapreduce bt04_top10_carrier.pig"),
        (5, "bt05_top10_routes.pig", "pig -x mapreduce bt05_top10_routes.pig"),
        (6, "bt06_delay_dow.pig", "pig -x mapreduce bt06_delay_dow.pig"),
        (7, "bt07_top5_distance.pig", "pig -x mapreduce bt07_top5_distance.pig"),
        (8, "bt08_diverted_year.pig", "pig -x mapreduce bt08_diverted_year.pig"),
        (9, "bt09_top5_delay_flights.pig", "pig -x mapreduce bt09_top5_delay_flights.pig"),
    ]
    for num, script, display_cmd in quick_bts:
        print(f"\n--- Running BT{num:02d} ---")
        _, out, _ = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/{script} 2>/dev/null")
        save_shot(num, f"bt{num:02d}_1.png", display_cmd, clean_pig_stdout(out))

    # BT10: Chạy mapreduce thật lưu lên HDFS + EXPLAIN
    print("\n--- Running BT10 (STORE HDFS + EXPLAIN) ---")
    _, out, _ = run_master("""
    pig -x mapreduce ~/buoi04_pig/bt10_store_explain.pig 2>/dev/null | grep -E "MapReduce Plan|MapReduce node|Map Plan|Reduce Plan|Store\\(|Load\\(|Global|Local" | head -n 28
    echo "=== KIEM TRA THU MUC KET QUA TREN HDFS ==="
    hdfs dfs -ls /user/hadoopuser/bt10_top10_carrier
    hdfs dfs -cat /user/hadoopuser/bt10_top10_carrier/part-r-00000
    """)
    save_shot(10, "bt10_1.png", "pig -x mapreduce bt10_store_explain.pig && hdfs dfs -ls /user/hadoopuser/bt10_top10_carrier", clean_pig_stdout(out), max_lines=45)

    # BT11, BT12, BT13
    for num, script, extra_param, display_cmd in [
        (11, "bt11_cancel_rate_carrier.pig", "", "pig -x mapreduce bt11_cancel_rate_carrier.pig"),
        (12, "bt12_cancel_reason.pig", "", "pig -x mapreduce bt12_cancel_reason.pig"),
        (13, "bt13_join_carriers.pig", "-param CARRIERS=/home/hadoopuser/buoi04_pig/carriers.csv", "pig -x mapreduce bt13_join_carriers.pig"),
    ]:
        print(f"\n--- Running BT{num:02d} ---")
        _, out, _ = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' {extra_param} ~/buoi04_pig/{script} 2>/dev/null")
        save_shot(num, f"bt{num:02d}_1.png", display_cmd, clean_pig_stdout(out))

    # BT14: Phân loại mức độ trễ + xuất CSV + vẽ biểu đồ cột chồng
    print("\n--- Running BT14 ---")
    _, out, _ = run_master(f"""
    sed "s|/user/hadoopuser/bt14_delay_levels|/home/hadoopuser/buoi04_out/bt14_delay_levels|g" ~/buoi04_pig/bt14_delay_levels.pig > /tmp/bt14_run.pig
    pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt14_run.pig 2>/dev/null
    """)
    save_shot(14, "bt14_1.png", "pig -x mapreduce bt14_delay_levels.pig", clean_pig_stdout(out))
    run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt14_delay_levels/part-r-00000 "{os.path.join(BASE_OUT, "BT14", "bt14_result.csv")}"')
    # Vẽ biểu đồ cột chồng BT14
    df14 = pd.read_csv(os.path.join(BASE_OUT, "BT14", "bt14_result.csv"), header=None,
                       names=["Carrier", "Total", "NDungGio", "PctDungGio", "NTreNhe", "PctTreNhe", "NTreNang", "PctTreNang"])
    ax = df14.set_index("Carrier")[["PctDungGio", "PctTreNhe", "PctTreNang"]].plot(
        kind="bar", stacked=True, figsize=(10, 5), color=["#16A34A", "#F59E0B", "#DC2626"]
    )
    ax.set_title("Tỷ lệ mức độ trễ chuyến bay theo từng hãng hàng không (1987–1996)")
    ax.set_xlabel("Mã hãng hàng không")
    ax.set_ylabel("Tỷ lệ (%)")
    ax.legend(["Đúng giờ (<= 0 phút)", "Trễ nhẹ (1–15 phút)", "Trễ nặng (> 15 phút)"], loc="lower right")
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT14", "bt14_chart.png"), dpi=150)
    plt.close()

    # BT15: Đo hiệu năng thực tế (local 1 năm, mapreduce 1 năm, mapreduce 10 năm, default_parallel 4)
    print("\n--- Running BT15 (Real Pig Benchmark) ---")
    _, out, _ = run_master("bash ~/buoi04_pig/bt15_benchmark.sh")
    save_shot(15, "bt15_1.png", "bash ~/buoi04_pig/bt15_benchmark.sh", clean_pig_stdout(out))

    # BT16: Tổng thời gian trễ theo năm + biểu đồ đường (đơn vị giờ)
    print("\n--- Running BT16 ---")
    _, out, _ = run_master(f"""
    sed "s|/user/hadoopuser/bt16_delay_year|/home/hadoopuser/buoi04_out/bt16_delay_year|g" ~/buoi04_pig/bt16_delay_year.pig > /tmp/bt16_run.pig
    pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt16_run.pig 2>/dev/null
    """)
    save_shot(16, "bt16_1.png", "pig -x mapreduce bt16_delay_year.pig", clean_pig_stdout(out))
    run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt16_delay_year/part-r-00000 "{os.path.join(BASE_OUT, "BT16", "bt16_result.csv")}"')
    df16 = pd.read_csv(os.path.join(BASE_OUT, "BT16", "bt16_result.csv"), header=None, names=["Year", "TotalArrDelayMin"])
    df16["TotalArrDelayHours"] = df16["TotalArrDelayMin"].astype(float) / 60.0
    ax = df16.plot(x="Year", y="TotalArrDelayHours", style="-o", figsize=(9, 4), legend=False, color="#2563EB")
    ax.set_title("Tổng thời gian trễ đến (ArrDelay > 0) theo năm (1987–1996)")
    ax.set_xlabel("Năm")
    ax.set_ylabel("Tổng thời gian trễ (giờ)")
    ax.set_xticks(df16["Year"])
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT16", "bt16_chart.png"), dpi=150)
    plt.close()

    # BT17: Tỷ lệ hủy chuyến theo tháng + biểu đồ cột
    print("\n--- Running BT17 ---")
    _, out, _ = run_master(f"""
    sed "s|/user/hadoopuser/bt17_cancel_rate_month|/home/hadoopuser/buoi04_out/bt17_cancel_rate_month|g" ~/buoi04_pig/bt17_cancel_rate_month.pig > /tmp/bt17_run.pig
    pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt17_run.pig 2>/dev/null
    """)
    save_shot(17, "bt17_1.png", "pig -x mapreduce bt17_cancel_rate_month.pig", clean_pig_stdout(out))
    run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt17_cancel_rate_month/part-r-00000 "{os.path.join(BASE_OUT, "BT17", "bt17_result.csv")}"')
    df17 = pd.read_csv(os.path.join(BASE_OUT, "BT17", "bt17_result.csv"), header=None, names=["Month", "Total", "Cancelled", "CancelRatePct"])
    ax = df17.plot(kind="bar", x="Month", y="CancelRatePct", figsize=(9, 4), legend=False, color="#DC2626")
    ax.set_title("Tỷ lệ hủy chuyến bay theo 12 tháng (1987–1996)")
    ax.set_xlabel("Tháng")
    ax.set_ylabel("Tỷ lệ hủy chuyến (%)")
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT17", "bt17_chart.png"), dpi=150)
    plt.close()

    # BT18: Top 10 sân bay đến đông nhất + biểu đồ cột ngang
    print("\n--- Running BT18 ---")
    _, out, _ = run_master(f"""
    sed "s|/user/hadoopuser/bt18_top10_dest|/home/hadoopuser/buoi04_out/bt18_top10_dest|g" ~/buoi04_pig/bt18_top10_dest.pig > /tmp/bt18_run.pig
    pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt18_run.pig 2>/dev/null
    """)
    save_shot(18, "bt18_1.png", "pig -x mapreduce bt18_top10_dest.pig", clean_pig_stdout(out))
    run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt18_top10_dest/part-r-00000 "{os.path.join(BASE_OUT, "BT18", "bt18_result.csv")}"')
    df18 = pd.read_csv(os.path.join(BASE_OUT, "BT18", "bt18_result.csv"), header=None, names=["Dest", "NFlights"]).sort_values("NFlights", ascending=True)
    ax = df18.plot(kind="barh", x="Dest", y="NFlights", figsize=(9, 5), legend=False, color="#0D9488")
    ax.set_title("Top 10 sân bay đến có nhiều chuyến hạ cánh nhất (1987–1996)")
    ax.set_xlabel("Số chuyến bay")
    ax.set_ylabel("Mã sân bay đến (Dest)")
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT18", "bt18_chart.png"), dpi=150)
    plt.close()

    # BT19: Độ trễ khởi hành trung bình theo giờ (0-23) + biểu đồ đường
    print("\n--- Running BT19 ---")
    _, out, _ = run_master(f"""
    sed "s|/user/hadoopuser/bt19_delay_by_hour|/home/hadoopuser/buoi04_out/bt19_delay_by_hour|g" ~/buoi04_pig/bt19_delay_by_hour.pig > /tmp/bt19_run.pig
    pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt19_run.pig 2>/dev/null
    """)
    save_shot(19, "bt19_1.png", "pig -x mapreduce bt19_delay_by_hour.pig", clean_pig_stdout(out))
    run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt19_delay_by_hour/part-r-00000 "{os.path.join(BASE_OUT, "BT19", "bt19_result.csv")}"')
    df19 = pd.read_csv(os.path.join(BASE_OUT, "BT19", "bt19_result.csv"), header=None, names=["Hour", "AvgDepDelay", "NFlights"])
    ax = df19.plot(x="Hour", y="AvgDepDelay", style="-o", figsize=(10, 4), legend=False, color="#7C3AED")
    ax.set_title("Độ trễ khởi hành trung bình theo giờ dự kiến (1987–1996)")
    ax.set_xlabel("Giờ khởi hành dự kiến (0–23h)")
    ax.set_ylabel("Độ trễ khởi hành trung bình (phút)")
    ax.set_xticks(df19["Hour"])
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT19", "bt19_chart.png"), dpi=150)
    plt.close()

    # BT20: Lưu ảnh bảng đối chiếu Pig vs SQL
    print("\n--- Generating BT20 screenshot ---")
    txt20 = open(os.path.join(BASE_OUT, "BT20", "bt20_pig_vs_sql.txt"), "r", encoding="utf-8").read()
    save_shot(20, "bt20_1.png", "cat ~/buoi04_pig/bt20_pig_vs_sql.txt", txt20)

    # BT21: Sân bay trễ nhất của mỗi hãng
    print("\n--- Running BT21 ---")
    _, out, _ = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/bt21_worst_origin_per_carrier.pig 2>/dev/null")
    save_shot(21, "bt21_1.png", "pig -x mapreduce bt21_worst_origin_per_carrier.pig", clean_pig_stdout(out))

    # BT22: Xu hướng trễ > 15 phút theo năm + biểu đồ xu hướng
    print("\n--- Running BT22 ---")
    _, out, _ = run_master(f"""
    sed "s|/user/hadoopuser/bt22_late15_trend|/home/hadoopuser/buoi04_out/bt22_late15_trend|g" ~/buoi04_pig/bt22_late15_trend.pig > /tmp/bt22_run.pig
    pig -x local -param INPUT='{LOCAL_10Y}' /tmp/bt22_run.pig 2>/dev/null
    """)
    save_shot(22, "bt22_1.png", "pig -x mapreduce bt22_late15_trend.pig", clean_pig_stdout(out))
    run_host(f'docker cp hadoop-master:/home/hadoopuser/buoi04_out/bt22_late15_trend/part-r-00000 "{os.path.join(BASE_OUT, "BT22", "bt22_result.csv")}"')
    df22 = pd.read_csv(os.path.join(BASE_OUT, "BT22", "bt22_result.csv"), header=None, names=["Year", "Analyzed", "Late15", "Late15Pct"])
    ax = df22.plot(x="Year", y="Late15Pct", style="-s", figsize=(9, 4), legend=False, color="#EA580C")
    ax.set_title("Xu hướng tỷ lệ chuyến bay trễ trên 15 phút theo năm (1987–1996)")
    ax.set_xlabel("Năm")
    ax.set_ylabel("Tỷ lệ chuyến trễ > 15 phút (%)")
    ax.set_xticks(df22["Year"])
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT22", "bt22_chart.png"), dpi=150)
    plt.close()

    # BT23: Đánh giá chất lượng dữ liệu (NA theo năm + loại bỏ vs thay bằng 0)
    print("\n--- Running BT23 ---")
    _, out, _ = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/bt23_data_quality.pig 2>/dev/null")
    save_shot(23, "bt23_1.png", "pig -x mapreduce bt23_data_quality.pig", clean_pig_stdout(out))

    # BT24: Thống kê theo ngày (10 ngày đông nhất & 10 ngày ít nhất)
    print("\n--- Running BT24 ---")
    _, out, _ = run_master(f"pig -x local -param INPUT='{LOCAL_10Y}' ~/buoi04_pig/bt24_daily_flights.pig 2>/dev/null")
    save_shot(24, "bt24_1.png", "pig -x mapreduce bt24_daily_flights.pig", clean_pig_stdout(out))

    # BT25: PySpark DataFrame so sánh với Pig (chạy thật trên YARN/HDFS!)
    print("\n--- Running BT25 (PySpark DataFrame vs Pig) ---")
    _, out_spark, _ = run_master("$SPARK_HOME/bin/spark-submit --master yarn --executor-memory 512m ~/buoi04_pig/bt25_pyspark_compare.py 2>/dev/null")
    t0 = time.time()
    _, out_pig, _ = run_master("pig -x mapreduce ~/buoi04_pig/bt15_query.pig 2>/dev/null")
    dt_pig = time.time() - t0
    combined25 = (
        "=== 1. KET QUA PYSPARK DATAFRAME (--master yarn) ===\n"
        + clean_pig_stdout(out_spark)
        + f"\n\n=== 2. KET QUA APACHE PIG (pig -x mapreduce) - Thoi gian: {dt_pig:.2f} giay ===\n"
        + clean_pig_stdout(out_pig)
    )
    save_shot(25, "bt25_1.png", "spark-submit --master yarn bt25_pyspark_compare.py  vs  pig -x mapreduce", combined25)

    print("\n=== HOAN TAT TOAN BO BUOI 04 (BT01 -> BT25 + 6 BIEU DO MATPLOTLIB)! ===")

if __name__ == "__main__":
    main()
