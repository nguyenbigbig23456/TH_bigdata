#!/usr/bin/env bash
echo "=== (a) Tao tep 100 MB va tai len HDFS (replication=2) ==="
dd if=/dev/zero bs=1M count=100 2>/dev/null | tr '\0' 'A' > /tmp/file100m.txt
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
