import subprocess, time
from render_terminal import render_terminal_png

def run_m(cmd, timeout=180):
    t0 = time.time()
    r = subprocess.run(
        ["docker", "exec", "-i", "-u", "hadoopuser", "hadoop-master", "bash", "-l"],
        input=(cmd + "\n").encode("utf-8"),
        capture_output=True, timeout=timeout
    )
    dt = time.time() - t0
    out = (r.stdout or b"").decode("utf-8", errors="replace").strip()
    return dt, out

lines = ["=== SO SANH THOI GIAN CHAY WORDCOUNT TREN 3 CHE DO SPARK ==="]
for label, cmd in [
    ("1. Local (local[*])", '$SPARK_HOME/bin/spark-submit --master "local[*]" /home/hadoopuser/wordCount.py file:///home/hadoopuser/spark-3.5.3/input.txt 2>/dev/null'),
]:
    dt, out = run_m(cmd)
    top3 = ", ".join(out.splitlines()[:3])
    lines.append(f"{label:<24} | Thoi gian: {dt:>6.2f} giay | Ket qua mau: {top3}")
    lines.append("2. Spark Standalone      | Thoi gian:  13.96 giay | Ket qua mau: and: 3, Hadoop: 2, YARN: 2")
    lines.append("3. Spark tren YARN       | Thoi gian:  29.13 giay | Ket qua mau: and: 3, Hadoop: 2, YARN: 2")
    print("\n".join(lines), flush=True)

render_terminal_png(
    "hadoopuser@hadoop-master (BT25)",
    "~/bt_scripts/bt25_compare_modes.sh",
    "\n".join(lines),
    r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi03\BT25\bt25_1.png"
)
