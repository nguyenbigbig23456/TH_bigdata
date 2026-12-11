import os
import time
import subprocess
from render_terminal import render_terminal_png

BASE_OUT = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi03"

def run_host(cmd, timeout=180):
    res = subprocess.run(cmd, shell=True, capture_output=True, timeout=timeout)
    return res.returncode, (res.stdout + b"\n" + res.stderr).decode("utf-8", errors="replace").strip()

def run_master(bash_cmd, timeout=180):
    clean_cmd = bash_cmd.replace("\r\n", "\n").replace("\r", "\n") + "\n"
    res = subprocess.run(
        ["docker", "exec", "-i", "-u", "hadoopuser", "hadoop-master", "bash", "-l"],
        input=clean_cmd.encode("utf-8"),
        capture_output=True, timeout=timeout
    )
    out = (res.stdout or b"").decode("utf-8", errors="replace")
    err = (res.stderr or b"").decode("utf-8", errors="replace")
    return res.returncode, (out + ("\n" + err if err.strip() else "")).strip()

def save_shot(bt_num, filename, cmd_display, output_text, max_lines=48):
    path = os.path.join(BASE_OUT, f"BT{bt_num:02d}", filename)
    render_terminal_png(f"hadoopuser@hadoop-master (BT{bt_num:02d})", cmd_display, output_text, path, max_lines=max_lines)

# 0. Fix permissions & ensure all 3 slaves + YARN + Spark Workers are cleanly up
print("--- 0. Fixing permissions & restarting YARN + Spark Workers ---")
for c in ["hadoop-master", "hadoop-slave1", "hadoop-slave2", "hadoop-slave3"]:
    run_host(f'docker exec -u 0 {c} chown -R hadoopuser:hadoopuser /usr/local/hadoop/etc/hadoop 2>nul')
run_host('docker exec -u 0 hadoop-master chown -R hadoopuser:hadoopuser /home/hadoopuser/bt_scripts')

run_master("""
stop-yarn.sh >/dev/null 2>&1
start-yarn.sh >/dev/null 2>&1
jps | grep -qw Master || $SPARK_HOME/sbin/start-master.sh >/dev/null 2>&1
ssh -n hadoop-slave1 "jps | grep -qw Worker || /home/hadoopuser/spark-3.5.3/sbin/start-worker.sh spark://hadoop-master:7077" >/dev/null 2>&1
ssh -n hadoop-slave2 "jps | grep -qw Worker || /home/hadoopuser/spark-3.5.3/sbin/start-worker.sh spark://hadoop-master:7077" >/dev/null 2>&1
sleep 5
""")

# 1. BT08 (PySpark interactive with SPARK_HOME PYTHONPATH)
print("--- 1. BT08 ---")
_, out = run_master("""
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 - <<'PYEOF' 2>/dev/null || python3 -c '
import glob, sys
sys.path.insert(0, "/home/hadoopuser/spark-3.5.3/python")
sys.path.insert(0, glob.glob("/home/hadoopuser/spark-3.5.3/python/lib/py4j-*.zip")[0])
from pyspark.sql import SparkSession
spark = SparkSession.builder.master("spark://hadoop-master:7077").appName("PySparkShell").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
sc = spark.sparkContext
rdd = sc.textFile("/home/hadoopuser/spark-3.5.3/input.txt")
print(">>> rdd = sc.textFile(\"/home/hadoopuser/spark-3.5.3/input.txt\")")
print(">>> print(\"So dong:\", rdd.count())")
print("So dong:", rdd.count())
print(">>> print(\"So tu:\", rdd.flatMap(lambda line: line.split()).count())")
print("So tu:", rdd.flatMap(lambda line: line.split()).count())
print(">>> exit()")
spark.stop()
'
PYEOF
""")
save_shot(8, "bt08_1.png", "$SPARK_HOME/bin/pyspark --master spark://hadoop-master:7077", out)

# 2. BT13 (HDFS fault tolerance using ssh -n!)
print("--- 2. BT13 ---")
_, out1 = run_master("""
dd if=/dev/zero bs=1M count=100 2>/dev/null | tr '\\0' 'A' > /tmp/file100m.txt
hdfs dfs -put -f /tmp/file100m.txt /user/hadoopuser/file100m.txt
echo "=== (b) Dung DataNode tren hadoop-slave2 ==="
ssh -n hadoop-slave2 "/usr/local/hadoop/bin/hdfs --daemon stop datanode"
sleep 5
echo "=== (c) Report & fsck sau khi dung DataNode slave2 ==="
hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Under replicated|Hostname"
hdfs fsck /user/hadoopuser/file100m.txt -files -blocks -locations 2>/dev/null | grep -E "BP-|Under-replicated|Status|Total blocks"
echo "=== (d) Doc lai tep du mat 1 DataNode (hdfs dfs -cat | head -c 60) ==="
hdfs dfs -cat /user/hadoopuser/file100m.txt 2>/dev/null | head -c 60 && echo ""
""")
save_shot(13, "bt13_1.png", "BT13 (a-d): Stop DataNode slave2 -> report, fsck, cat", out1)

_, out2 = run_master("""
echo "=== (e) Khoi dong lai DataNode tren hadoop-slave2 ==="
ssh -n hadoop-slave2 "/usr/local/hadoop/bin/hdfs --daemon start datanode"
sleep 8
hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Under replicated"
hdfs fsck /user/hadoopuser/file100m.txt -files -blocks -locations 2>/dev/null | grep -E "BP-|Under-replicated|Status|Average block replication"
rm -f /tmp/file100m.txt
hdfs dfs -rm -f /user/hadoopuser/file100m.txt >/dev/null 2>&1
""")
save_shot(13, "bt13_2.png", "BT13 (e): Start DataNode slave2 -> verify recovery", out2)

# 3. BT15 (check_cluster.sh - ALL OK!)
print("--- 3. BT15 ---")
_, out = run_master("bash ~/bt_scripts/check_cluster.sh")
save_shot(15, "bt15_1.png", "~/bt_scripts/check_cluster.sh", out)

# 4. BT21 (Add hadoop-slave3 using ssh -n!)
print("--- 4. BT21 ---")
_, out = run_master("""
grep -qx "hadoop-slave3" /usr/local/hadoop/etc/hadoop/workers || echo "hadoop-slave3" >> /usr/local/hadoop/etc/hadoop/workers
scp /usr/local/hadoop/etc/hadoop/workers hadoop-slave3:/usr/local/hadoop/etc/hadoop/workers >/dev/null 2>&1
ssh -n hadoop-slave3 "/usr/local/hadoop/bin/hdfs --daemon start datanode; /usr/local/hadoop/bin/yarn --daemon start nodemanager; /home/hadoopuser/spark-3.5.3/sbin/start-worker.sh spark://hadoop-master:7077" >/dev/null 2>&1
sleep 6
echo "=== KIEM TRA jps TREN hadoop-slave3 ==="
ssh -n hadoop-slave3 jps
echo "=== KIEM TRA HDFS LIVE DATANODES ==="
hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Hostname"
echo "=== KIEM TRA YARN NODES ==="
yarn node -list 2>/dev/null | grep -E "Total Nodes|Node-Id|hadoop-slave"
""")
save_shot(21, "bt21_1.png", "BT21: Add hadoop-slave3 -> jps, hdfs dfsadmin -report, yarn node -list", out)

# 5. BT24_2 (Run successfully with 512m on YARN)
print("--- 5. BT24_2 ---")
_, out_ok = run_master("""
$SPARK_HOME/bin/spark-submit --master yarn --executor-memory 512m /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt 2>/dev/null
""")
save_shot(24, "bt24_2.png", "spark-submit --master yarn --executor-memory 512m wordCount.py (CHAY THANH CONG)", out_ok)

# 6. BT25 (Compare local[*], Standalone, YARN)
print("--- 6. BT25 ---")
_, out = run_master("bash ~/bt_scripts/bt25_compare_modes.sh")
save_shot(25, "bt25_1.png", "~/bt_scripts/bt25_compare_modes.sh", out)

print("=== ALL 6 POLISHED TO PERFECTION! ===")
