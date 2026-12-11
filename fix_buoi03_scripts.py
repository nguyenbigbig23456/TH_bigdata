import os

BASE = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi03"

SCRIPTS = {
    r"BT01\bt01_network.sh": """#!/usr/bin/env bash
for h in hadoop-master hadoop-slave1 hadoop-slave2; do
  echo "=== $h ==="
  ssh "$h" "hostname; ip -4 addr show eth0 | grep inet"
done
echo "=== Ping tu master -> slave1, slave2 ==="
ping -c 3 hadoop-slave1
ping -c 3 hadoop-slave2
echo "=== Ping tu slave1 -> master, slave2 ==="
ssh hadoop-slave1 "ping -c 3 hadoop-master && ping -c 3 hadoop-slave2"
""",
    r"BT02\bt02_jps.sh": """#!/usr/bin/env bash
echo "=== hadoop-master ==="
jps
echo "=== hadoop-slave1 ==="
ssh hadoop-slave1 jps
echo "=== hadoop-slave2 ==="
ssh hadoop-slave2 jps
""",
    r"BT03\bt03_hdfs_basic.sh": """#!/usr/bin/env bash
set -x
hdfs dfs -mkdir -p /user/hadoopuser/input
hdfs dfs -put -f ~/spark-3.5.3/input.txt /user/hadoopuser/input/
hdfs dfs -ls /user/hadoopuser/input
hdfs dfs -cat /user/hadoopuser/input/input.txt
hdfs dfs -get -f /user/hadoopuser/input/input.txt ~/input_copy.txt
ls -la ~/input_copy.txt
""",
    r"BT04\bt04_hdfs_report.sh": """#!/usr/bin/env bash
hdfs dfsadmin -report
""",
    r"BT05\bt05_fsck.sh": """#!/usr/bin/env bash
hdfs fsck /user/hadoopuser/input -files -blocks -locations
""",
    r"BT06\bt06_yarn_mr.sh": """#!/usr/bin/env bash
hdfs dfs -rm -r -f /user/hadoopuser/out_mr
yarn jar "$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.3.6.jar" \\
  wordcount /user/hadoopuser/input /user/hadoopuser/out_mr
echo "=== KET QUA WORDCOUNT MAPREDUCE ==="
hdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000
""",
    r"BT09\bt09_submit_limit.sh": """#!/usr/bin/env bash
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \\
  --executor-memory 512m --total-executor-cores 2 \\
  /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt
""",
    r"BT10\bt10_stop_cluster.sh": """#!/usr/bin/env bash
ssh hadoop-slave1 "$SPARK_HOME/sbin/stop-worker.sh"
ssh hadoop-slave2 "$SPARK_HOME/sbin/stop-worker.sh"
$SPARK_HOME/sbin/stop-master.sh
stop-yarn.sh
stop-dfs.sh

echo "=== Kiem tra jps tren 3 may sau khi dung ==="
echo "Master:" && jps
echo "Slave1:" && ssh hadoop-slave1 jps
echo "Slave2:" && ssh hadoop-slave2 jps
""",
    r"BT11\bt11_hdfs_vs_local.sh": """#!/usr/bin/env bash
echo "=== 1. Doc tu HDFS (thanh cong tren moi Worker) ==="
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \\
  /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt

echo ""
echo "=== 2. Doc tu file:// chi co tren Master (se bao loi tren Worker) ==="
cp ~/spark-3.5.3/input.txt /tmp/only_master_input.txt
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \\
  /home/hadoopuser/wordCount.py file:///tmp/only_master_input.txt
""",
    r"BT12\bt12_spark_yarn.sh": """#!/usr/bin/env bash
export HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop

echo "=== 1. Chay --master yarn --deploy-mode client ==="
$SPARK_HOME/bin/spark-submit --master yarn --deploy-mode client \\
  /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt

echo ""
echo "=== 2. Chay --master yarn --deploy-mode cluster ==="
$SPARK_HOME/bin/spark-submit --master yarn --deploy-mode cluster \\
  /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt
""",
    r"BT13\bt13_hdfs_fault_tolerance.sh": """#!/usr/bin/env bash
echo "=== (a) Tao tep 100 MB va tai len HDFS (replication=2) ==="
dd if=/dev/zero bs=1M count=100 2>/dev/null | tr '\\0' 'A' > /tmp/file100m.txt
hdfs dfs -put -f /tmp/file100m.txt /user/hadoopuser/file100m.txt

echo "=== (b) Dung DataNode tren hadoop-slave2 ==="
ssh hadoop-slave2 "hdfs --daemon stop datanode"
sleep 5

echo "=== (c) Kiem tra dfsadmin -report va fsck khi mat 1 DataNode ==="
hdfs dfsadmin -report | grep -E "Live datanodes|Under replicated"
hdfs fsck /user/hadoopuser/file100m.txt -files -blocks -locations

echo "=== (d) Doc lai tep du mat DataNode ==="
hdfs dfs -cat /user/hadoopuser/file100m.txt | head -c 100 && echo ""

echo "=== (e) Khoi dong lai DataNode tren hadoop-slave2 va kiem tra khoi phuc ==="
ssh hadoop-slave2 "hdfs --daemon start datanode"
sleep 10
hdfs dfsadmin -report | grep "Live datanodes"
hdfs fsck /user/hadoopuser/file100m.txt -files -blocks -locations
rm -f /tmp/file100m.txt
""",
    r"BT14\bt14_blocksize_setrep.sh": """#!/usr/bin/env bash
echo "=== Tao tep thu 300 MB ==="
dd if=/dev/zero bs=1M count=300 2>/dev/null | tr '\\0' 'B' > /tmp/file300m.txt

echo "=== Tai len HDFS voi block size 32 MB va mac dinh 128 MB ==="
hdfs dfs -D dfs.blocksize=33554432 -put -f /tmp/file300m.txt /user/hadoopuser/file300m_32mb.txt
hdfs dfs -put -f /tmp/file300m.txt /user/hadoopuser/file300m_default.txt

echo "=== Kiem tra fsck tep 32 MB ==="
hdfs fsck /user/hadoopuser/file300m_32mb.txt -files -blocks

echo "=== Kiem tra fsck tep mac dinh (128 MB) ==="
hdfs fsck /user/hadoopuser/file300m_default.txt -files -blocks

echo "=== Giam he so sao luu xuong 1 bang setrep -w 1 ==="
hdfs dfs -setrep -w 1 /user/hadoopuser/file300m_32mb.txt
hdfs fsck /user/hadoopuser/file300m_32mb.txt -files -blocks
rm -f /tmp/file300m.txt
""",
    r"BT15\check_cluster.sh": """#!/usr/bin/env bash
echo "============================================================"
echo "        KIEM TRA TINH TRANG CUM HADOOP - YARN - SPARK"
echo "============================================================"
printf "%-36s | %-10s\\n" "Hang muc kiem tra" "Trang thai"
echo "------------------------------------------------------------"

for host in hadoop-master hadoop-slave1 hadoop-slave2; do
  if ping -c 1 -W 2 "$host" >/dev/null 2>&1; then
    printf "%-36s | %-10s\\n" "Ping $host" "OK"
  else
    printf "%-36s | %-10s\\n" "Ping $host" "LOI"
  fi
done

check_proc() {
  local host=$1
  local proc=$2
  if ssh -o BatchMode=yes -o ConnectTimeout=3 "$host" "/usr/lib/jvm/java-8-openjdk-amd64/bin/jps" 2>/dev/null | grep -qw "$proc"; then
    printf "%-36s | %-10s\\n" "$host: $proc" "OK"
  else
    printf "%-36s | %-10s\\n" "$host: $proc" "LOI"
  fi
}

check_proc hadoop-master NameNode
check_proc hadoop-master SecondaryNameNode
check_proc hadoop-master ResourceManager
check_proc hadoop-master Master

for slave in hadoop-slave1 hadoop-slave2; do
  check_proc "$slave" DataNode
  check_proc "$slave" NodeManager
  check_proc "$slave" Worker
done

check_port() {
  local name=$1
  local port=$2
  local code
  code=$(curl -s -o /dev/null -w "%{http_code}" "http://hadoop-master:$port")
  if [ "$code" = "200" ]; then
    printf "%-36s | %-10s\\n" "Web UI $name (:$port - HTTP $code)" "OK"
  else
    printf "%-36s | %-10s\\n" "Web UI $name (:$port - HTTP $code)" "LOI"
  fi
}

check_port "NameNode" 9870
check_port "ResourceManager" 8088
check_port "Spark Master" 8080
echo "============================================================"
""",
    r"BT16\bt16_cluster_plan.sh": """#!/usr/bin/env bash
for h in hadoop-master hadoop-slave1 hadoop-slave2; do
  echo "==============================="
  echo "NODE: $h"
  ssh "$h" "hostname -I; jps"
done
""",
    r"BT17\bt17_hdfs_ops.sh": """#!/usr/bin/env bash
set -x
hdfs dfs -mkdir -p /user/hadoopuser/bt17 /user/hadoopuser/bt17_backup
hdfs dfs -put -f ~/spark-3.5.3/input.txt /user/hadoopuser/bt17/demo.txt
hdfs dfs -ls /user/hadoopuser/bt17
hdfs dfs -cat /user/hadoopuser/bt17/demo.txt
hdfs dfs -cp -f /user/hadoopuser/bt17/demo.txt /user/hadoopuser/bt17_backup/demo_copy.txt
hdfs dfs -mv /user/hadoopuser/bt17_backup/demo_copy.txt /user/hadoopuser/bt17_backup/demo_renamed.txt
hdfs dfs -du -h /user/hadoopuser/bt17 /user/hadoopuser/bt17_backup
hdfs dfs -rm /user/hadoopuser/bt17_backup/demo_renamed.txt
hdfs dfs -ls /user/hadoopuser/bt17_backup
""",
    r"BT19\bt19_ssh_test.sh": """#!/usr/bin/env bash
echo "=== 1. Sao luu va xoa tam khoa SSH tren hadoop-slave2 ==="
ssh hadoop-slave2 "cp ~/.ssh/authorized_keys ~/.ssh/authorized_keys.bak && : > ~/.ssh/authorized_keys"

echo "=== 2. Thu SSH khong mat khau sang slave2 (se bao loi) ==="
ssh -o BatchMode=yes hadoop-slave2 hostname || echo "--> DA GHI NHAN LOI: Permission denied (khong the SSH khong mat khau!)"

echo "=== 3. Khoi phuc lai khoa SSH bang lenh tren PowerShell ==="
echo "docker exec -u hadoopuser hadoop-slave2 bash -c 'mv ~/.ssh/authorized_keys.bak ~/.ssh/authorized_keys'"
""",
    r"BT20\bt20_size_benchmark.sh": """#!/usr/bin/env bash
mkdir -p /tmp/bt20
python3 -c '
line = "Hadoop HDFS YARN and Apache Spark process big data fast across distributed cluster nodes\\n"
for mb in [1, 10, 50]:
    count = (mb * 1024 * 1024) // len(line)
    with open(f"/tmp/bt20/data_{mb}mb.txt", "w") as f:
        f.write(line * count)
    print(f"Da tao data_{mb}mb.txt")
'

hdfs dfs -mkdir -p /user/hadoopuser/bt20
for mb in 1 10 50; do
  hdfs dfs -put -f "/tmp/bt20/data_${mb}mb.txt" "/user/hadoopuser/bt20/"
  echo "=== Chay WordCount voi tep ${mb} MB ==="
  t1=$(date +%s.%N)
  $SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \\
    /home/hadoopuser/wordCount.py "hdfs:///user/hadoopuser/bt20/data_${mb}mb.txt" | head -n 5
  t2=$(date +%s.%N)
  python3 -c "print(f'--> Thoi gian (${mb} MB): {float($t2) - float($t1):.2f} giay')"
done
rm -rf /tmp/bt20
""",
    r"BT23\bt23_history_server.sh": """#!/usr/bin/env bash
hdfs dfs -mkdir -p /spark-logs

cat <<'EOF' > $SPARK_HOME/conf/spark-defaults.conf
spark.eventLog.enabled           true
spark.eventLog.dir               hdfs://hadoop-master:9000/spark-logs
spark.history.fs.logDirectory    hdfs://hadoop-master:9000/spark-logs
spark.history.ui.port            18080
EOF

$SPARK_HOME/sbin/start-history-server.sh

$SPARK_HOME/bin/spark-submit --master yarn /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt

echo "--> Mo trinh duyet http://localhost:18080 de xem 2 ung dung da ket thuc!"
""",
    r"BT25\bt25_compare_modes.sh": """#!/usr/bin/env bash
for mode in "local[*]" "spark://hadoop-master:7077" "yarn"; do
  echo "=== Che do: $mode ==="
  t1=$(date +%s.%N)
  if [ "$mode" = "local[*]" ]; then
    $SPARK_HOME/bin/spark-submit --master "$mode" /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt | head -n 5
  else
    $SPARK_HOME/bin/spark-submit --master "$mode" /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt | head -n 5
  fi
  t2=$(date +%s.%N)
  python3 -c "print(f'--> Thoi gian ($mode): {float($t2) - float($t1):.2f} giay')"
done
"""
}

for rel, content in SCRIPTS.items():
    full = os.path.join(BASE, rel)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"OK ({len(content):>4} bytes): {rel}")
