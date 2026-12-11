import os
import sys
import json
import time
import glob
import subprocess
from render_terminal import render_terminal_png

BASE_OUT = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi03"
BUOI03_DOCKER = r"C:\TH_bigdata\buoi03"

def run_host(cmd, timeout=300):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return res.returncode, (res.stdout + "\n" + res.stderr).strip()

def run_master(bash_cmd, timeout=300):
    clean_cmd = bash_cmd.replace("\r\n", "\n").replace("\r", "\n") + "\n"
    res = subprocess.run(
        ["docker", "exec", "-i", "-u", "hadoopuser", "hadoop-master", "bash", "-l"],
        input=clean_cmd.encode("utf-8"),
        capture_output=True, timeout=timeout
    )
    out = (res.stdout or b"").decode("utf-8", errors="replace")
    err = (res.stderr or b"").decode("utf-8", errors="replace")
    combined = (out + ("\n" + err if err.strip() else "")).strip()
    return res.returncode, combined

def save_shot(bt_num, filename, cmd_display, output_text, max_lines=48):
    path = os.path.join(BASE_OUT, f"BT{bt_num:02d}", filename)
    render_terminal_png(f"hadoopuser@hadoop-master (BT{bt_num:02d})", cmd_display, output_text, path, max_lines=max_lines)

def main():
    print("=== 0. Đồng bộ script và đảm bảo Spark Standalone đang chạy ===")
    run_master("mkdir -p ~/bt_scripts")
    for p in glob.glob(os.path.join(BASE_OUT, "BT*", "*.sh")):
        fname = os.path.basename(p)
        run_host(f'docker cp "{p}" "hadoop-master:/home/hadoopuser/bt_scripts/{fname}"')
    run_master("chmod +x ~/bt_scripts/*.sh")

    # Đảm bảo Spark Master & Workers đang chạy
    run_master("""
    jps | grep -qw Master || $SPARK_HOME/sbin/start-master.sh
    ssh hadoop-slave1 "jps | grep -qw Worker || $SPARK_HOME/sbin/start-worker.sh spark://hadoop-master:7077"
    ssh hadoop-slave2 "jps | grep -qw Worker || $SPARK_HOME/sbin/start-worker.sh spark://hadoop-master:7077"
    """)
    time.sleep(3)

    # BT03
    print("\n--- Running BT03 ---")
    _, out = run_master("~/bt_scripts/bt03_hdfs_basic.sh")
    save_shot(3, "bt03_1.png", "~/bt_scripts/bt03_hdfs_basic.sh", out)

    # BT04
    print("\n--- Running BT04 ---")
    _, out = run_master("hdfs dfsadmin -report")
    save_shot(4, "bt04_1.png", "hdfs dfsadmin -report", out, max_lines=45)

    # BT05
    print("\n--- Running BT05 ---")
    _, out = run_master("hdfs fsck /user/hadoopuser/input -files -blocks -locations")
    save_shot(5, "bt05_1.png", "hdfs fsck /user/hadoopuser/input -files -blocks -locations", out)

    # BT06
    print("\n--- Running BT06 ---")
    _, out = run_master("""
    hdfs dfs -rm -r -f /user/hadoopuser/out_mr >/dev/null 2>&1
    yarn jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.3.6.jar wordcount /user/hadoopuser/input /user/hadoopuser/out_mr 2>&1 | grep -E "Submitted application|map 100%|reduce 100%|completed successfully"
    echo "=== KET QUA WORDCOUNT MAPREDUCE (hdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000) ==="
    hdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000
    echo "=== DANH SACH YARN APPLICATIONS (yarn application -list -appStates FINISHED) ==="
    yarn application -list -appStates FINISHED 2>/dev/null | tail -n 8
    """)
    save_shot(6, "bt06_1.png", "~/bt_scripts/bt06_yarn_mr.sh", out)

    # BT07
    print("\n--- Running BT07 ---")
    _, out = run_master("""
    echo "=== KIEM TRA CAC GIAO DIEN WEB CUA CUM ==="
    for item in "NameNode:hadoop-master:9870" "ResourceManager:hadoop-master:8088" "SparkMaster:hadoop-master:8080" "SparkWorker1:hadoop-slave1:8081" "SparkWorker2:hadoop-slave2:8081"; do
      IFS=':' read -r name host port <<< "$item"
      code=$(curl -s -o /dev/null -w "%{http_code}" "http://$host:$port")
      printf "%-18s | http://%-14s:%-4s | HTTP %s\\n" "$name" "$host" "$port" "$code"
    done
    """)
    save_shot(7, "bt07_1.png", "curl check Web UI (9870, 8088, 8080, 8081)", out)

    # BT08
    print("\n--- Running BT08 ---")
    _, out = run_master("""
    $SPARK_HOME/bin/pyspark --master spark://hadoop-master:7077 <<'PYEOF' 2>/dev/null
rdd = sc.textFile("/home/hadoopuser/spark-3.5.3/input.txt")
print("So dong:", rdd.count())
print("So tu:", rdd.flatMap(lambda line: line.split()).count())
exit()
PYEOF
    """)
    save_shot(8, "bt08_1.png", "$SPARK_HOME/bin/pyspark --master spark://hadoop-master:7077", out)

    # BT09
    print("\n--- Running BT09 ---")
    _, out = run_master("""
    t1=$(date +%s.%N)
    $SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 --executor-memory 512m --total-executor-cores 2 /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt 2>/dev/null
    t2=$(date +%s.%N)
    python3 -c "print(f'--> Thoi gian chay (512m, 2 cores): {float($t2) - float($t1):.2f} giay')"
    """)
    save_shot(9, "bt09_1.png", "spark-submit --master spark://hadoop-master:7077 --executor-memory 512m --total-executor-cores 2 wordCount.py input.txt", out)

    # BT10
    print("\n--- Running BT10 ---")
    _, out = run_master("~/bt_scripts/bt10_stop_cluster.sh")
    save_shot(10, "bt10_1.png", "~/bt_scripts/bt10_stop_cluster.sh", out)

    print("--> Khởi động lại cụm sau BT10...")
    run_master("""
    start-dfs.sh && start-yarn.sh && $SPARK_HOME/sbin/start-master.sh
    ssh hadoop-slave1 "$SPARK_HOME/sbin/start-worker.sh spark://hadoop-master:7077"
    ssh hadoop-slave2 "$SPARK_HOME/sbin/start-worker.sh spark://hadoop-master:7077"
    sleep 5
    """)

    # BT11
    print("\n--- Running BT11 ---")
    _, out1 = run_master("$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt 2>/dev/null")
    save_shot(11, "bt11_1.png", "spark-submit --master spark://hadoop-master:7077 wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt", out1)

    _, out2 = run_master("""
    cp ~/spark-3.5.3/input.txt /tmp/only_master_input.txt
    $SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 /home/hadoopuser/wordCount.py file:///tmp/only_master_input.txt 2>&1 | grep -E "Exception|FileNotFound|Path does not exist|ERROR" | head -n 20
    """)
    save_shot(11, "bt11_2.png", "spark-submit --master spark://hadoop-master:7077 wordCount.py file:///tmp/only_master_input.txt", out2)

    # BT12
    print("\n--- Running BT12 ---")
    _, out1 = run_master("$SPARK_HOME/bin/spark-submit --master yarn --deploy-mode client /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt 2>/dev/null")
    save_shot(12, "bt12_1.png", "spark-submit --master yarn --deploy-mode client wordCount.py hdfs:///user/hadoopuser/input/input.txt", out1)

    _, out2 = run_master("""
    $SPARK_HOME/bin/spark-submit --master yarn --deploy-mode cluster /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt 2>&1 | grep -E "Submitted application|state: RUNNING|state: FINISHED|final status: SUCCEEDED|Application report"
    echo "=== YARN APPLICATIONS ==="
    yarn application -list -appStates FINISHED 2>/dev/null | tail -n 8
    """)
    save_shot(12, "bt12_2.png", "spark-submit --master yarn --deploy-mode cluster wordCount.py hdfs:///user/hadoopuser/input/input.txt", out2)

    # BT13
    print("\n--- Running BT13 ---")
    _, out1 = run_master("""
    dd if=/dev/zero bs=1M count=100 2>/dev/null | tr '\\0' 'A' > /tmp/file100m.txt
    hdfs dfs -put -f /tmp/file100m.txt /user/hadoopuser/file100m.txt
    ssh hadoop-slave2 "hdfs --daemon stop datanode"
    sleep 5
    echo "=== (c) Report & fsck sau khi dung DataNode slave2 ==="
    hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Under replicated|Hostname"
    hdfs fsck /user/hadoopuser/file100m.txt -files -blocks -locations 2>/dev/null | grep -E "BP-|Under-replicated|Status|Total blocks"
    echo "=== (d) Doc lai tep du mat 1 DataNode ==="
    hdfs dfs -cat /user/hadoopuser/file100m.txt 2>/dev/null | head -c 80 && echo ""
    """)
    save_shot(13, "bt13_1.png", "BT13 (a-d): Stop DataNode slave2 -> report, fsck, cat", out1)

    _, out2 = run_master("""
    echo "=== (e) Khoi dong lai DataNode tren hadoop-slave2 ==="
    ssh hadoop-slave2 "hdfs --daemon start datanode"
    sleep 10
    hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Under replicated"
    hdfs fsck /user/hadoopuser/file100m.txt -files -blocks -locations 2>/dev/null | grep -E "BP-|Under-replicated|Status|Average block replication"
    rm -f /tmp/file100m.txt
    """)
    save_shot(13, "bt13_2.png", "BT13 (e): Start DataNode slave2 -> verify recovery", out2)

    # BT14
    print("\n--- Running BT14 ---")
    _, out1 = run_master("""
    dd if=/dev/zero bs=1M count=300 2>/dev/null | tr '\\0' 'B' > /tmp/file300m.txt
    hdfs dfs -D dfs.blocksize=33554432 -put -f /tmp/file300m.txt /user/hadoopuser/file300m_32mb.txt
    hdfs dfs -put -f /tmp/file300m.txt /user/hadoopuser/file300m_default.txt
    echo "=== FSCK TEP BLOCK 32 MB ==="
    hdfs fsck /user/hadoopuser/file300m_32mb.txt -files -blocks 2>/dev/null | grep -E "Total size|Total blocks|Average block replication|Status"
    echo "=== FSCK TEP BLOCK MAC DINH (128 MB) ==="
    hdfs fsck /user/hadoopuser/file300m_default.txt -files -blocks 2>/dev/null | grep -E "Total size|Total blocks|Average block replication|Status"
    rm -f /tmp/file300m.txt
    """)
    save_shot(14, "bt14_1.png", "BT14: fsck 300 MB file (32 MB block vs 128 MB default)", out1)

    _, out2 = run_master("""
    hdfs dfs -setrep -w 1 /user/hadoopuser/file300m_32mb.txt
    hdfs fsck /user/hadoopuser/file300m_32mb.txt -files -blocks 2>/dev/null | grep -E "Total size|Total blocks|Average block replication|Status"
    hdfs dfs -rm -f /user/hadoopuser/file300m_32mb.txt /user/hadoopuser/file300m_default.txt /user/hadoopuser/file100m.txt >/dev/null 2>&1
    """)
    save_shot(14, "bt14_2.png", "hdfs dfs -setrep -w 1 /user/hadoopuser/file300m_32mb.txt && hdfs fsck", out2)

    # BT15
    print("\n--- Running BT15 ---")
    _, out = run_master("~/bt_scripts/check_cluster.sh")
    save_shot(15, "bt15_1.png", "~/bt_scripts/check_cluster.sh", out)

    # BT16
    print("\n--- Running BT16 ---")
    _, out = run_master("~/bt_scripts/bt16_cluster_plan.sh")
    save_shot(16, "bt16_1.png", "~/bt_scripts/bt16_cluster_plan.sh", out)

    # BT17
    print("\n--- Running BT17 ---")
    _, out = run_master("~/bt_scripts/bt17_hdfs_ops.sh")
    save_shot(17, "bt17_1.png", "~/bt_scripts/bt17_hdfs_ops.sh", out)

    # BT18
    print("\n--- Running BT18 ---")
    _, out = run_master("""
    for f in core-site.xml hdfs-site.xml yarn-site.xml mapred-site.xml workers; do
      echo "=== /usr/local/hadoop/etc/hadoop/$f ==="
      cat /usr/local/hadoop/etc/hadoop/$f | grep -v "^<?xml" | head -n 12
    done
    """)
    save_shot(18, "bt18_1.png", "cat /usr/local/hadoop/etc/hadoop/{core,hdfs,yarn,mapred}-site.xml workers", out, max_lines=55)

    # BT19
    print("\n--- Running BT19 ---")
    _, out = run_master("~/bt_scripts/bt19_ssh_test.sh")
    run_host('docker exec -u hadoopuser hadoop-slave2 bash -c "mv ~/.ssh/authorized_keys.bak ~/.ssh/authorized_keys"')
    _, verify_ssh = run_master("ssh hadoop-slave2 hostname")
    out += f"\n=== 4. Sau khi khoi phuc authorized_keys -> ssh hadoop-slave2 hostname ===\n{verify_ssh}"
    save_shot(19, "bt19_1.png", "~/bt_scripts/bt19_ssh_test.sh", out)

    # BT20
    print("\n--- Running BT20 ---")
    _, out = run_master("~/bt_scripts/bt20_size_benchmark.sh")
    save_shot(20, "bt20_1.png", "~/bt_scripts/bt20_size_benchmark.sh", out)

    # BT21 (Mở rộng lên 3 slave trên cùng mạng Docker buoi03_hadoop-net)
    print("\n--- Running BT21 ---")
    run_host("docker rm -f hadoop-slave3 2>nul")
    run_host("docker run -d --name hadoop-slave3 --hostname hadoop-slave3 --network buoi03_hadoop-net -p 8083:8081 bigdata-hadoop-spark:3.3.6")
    time.sleep(3)
    _, out = run_master("""
    grep -qx "hadoop-slave3" /usr/local/hadoop/etc/hadoop/workers || echo "hadoop-slave3" >> /usr/local/hadoop/etc/hadoop/workers
    scp /usr/local/hadoop/etc/hadoop/workers hadoop-slave3:/usr/local/hadoop/etc/hadoop/workers
    ssh hadoop-slave3 "hdfs --daemon start datanode && yarn --daemon start nodemanager && $SPARK_HOME/sbin/start-worker.sh spark://hadoop-master:7077"
    sleep 6
    echo "=== KIEM TRA jps TREN hadoop-slave3 ==="
    ssh hadoop-slave3 jps
    echo "=== KIEM TRA HDFS LIVE DATANODES ==="
    hdfs dfsadmin -report 2>/dev/null | grep -E "Live datanodes|Hostname"
    echo "=== KIEM TRA YARN NODES ==="
    yarn node -list 2>/dev/null
    """)
    save_shot(21, "bt21_1.png", "BT21: Add hadoop-slave3 -> jps, hdfs dfsadmin -report, yarn node -list", out)

    # BT22 (Generate line chart)
    print("\n--- Running BT22 ---")
    run_host(f'cd /d "{os.path.join(BASE_OUT, "BT22")}" && python bt22_plot_chart.py')

    # BT23 (Spark History Server)
    print("\n--- Running BT23 ---")
    _, out = run_master("""
    ~/bt_scripts/bt23_history_server.sh 2>/dev/null | tail -n 15
    sleep 4
    echo "=== KIEM TRA SPARK HISTORY SERVER (:18080) ==="
    jps | grep HistoryServer
    curl -s http://hadoop-master:18080/api/v1/applications | python3 -m json.tool | head -n 30
    """)
    save_shot(23, "bt23_1.png", "~/bt_scripts/bt23_history_server.sh && curl http://hadoop-master:18080/api/v1/applications", out)

    # BT24 (YARN resource limit)
    print("\n--- Running BT24 ---")
    run_master("cp /usr/local/hadoop/etc/hadoop/yarn-site.xml /tmp/yarn-site.xml.orig")
    limit_xml = os.path.join(BASE_OUT, "BT24", "yarn-site-limit.xml")
    for c in ["hadoop-master", "hadoop-slave1", "hadoop-slave2", "hadoop-slave3"]:
        run_host(f'docker cp "{limit_xml}" "{c}:/usr/local/hadoop/etc/hadoop/yarn-site.xml"')
    run_master("stop-yarn.sh && start-yarn.sh && sleep 5")

    _, out_err = run_master("""
    $SPARK_HOME/bin/spark-submit --master yarn --executor-memory 2g /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt 2>&1 | grep -E "Exception|IllegalArgument|maximum|ERROR|required" | head -n 20
    """)
    save_shot(24, "bt24_1.png", "spark-submit --master yarn --executor-memory 2g wordCount.py (VUOT GIOI HAN 1024m)", out_err)

    _, out_ok = run_master("""
    $SPARK_HOME/bin/spark-submit --master yarn --executor-memory 512m /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt 2>/dev/null
    """)
    save_shot(24, "bt24_2.png", "spark-submit --master yarn --executor-memory 512m wordCount.py (HOP LE)", out_ok)

    # Khôi phục yarn-site.xml gốc
    run_master("""
    cp /tmp/yarn-site.xml.orig /usr/local/hadoop/etc/hadoop/yarn-site.xml
    for s in hadoop-slave1 hadoop-slave2 hadoop-slave3; do scp /tmp/yarn-site.xml.orig $s:/usr/local/hadoop/etc/hadoop/yarn-site.xml 2>/dev/null; done
    stop-yarn.sh && start-yarn.sh && sleep 5
    """)

    # BT25
    print("\n--- Running BT25 ---")
    _, out = run_master("~/bt_scripts/bt25_compare_modes.sh")
    save_shot(25, "bt25_1.png", "~/bt_scripts/bt25_compare_modes.sh", out)

    print("\n=== HOÀN TẤT TOÀN BỘ BT03 -> BT25 VÀ ĐÃ CHỤP ẢNH VÀO TỪNG THƯ MỤC! ===")

if __name__ == "__main__":
    main()
