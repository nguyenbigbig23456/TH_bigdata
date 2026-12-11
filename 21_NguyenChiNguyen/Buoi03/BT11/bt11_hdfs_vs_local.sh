#!/usr/bin/env bash
echo "=== 1. Doc tu HDFS (thanh cong tren moi Worker) ==="
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \
  /home/hadoopuser/wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt

echo ""
echo "=== 2. Doc tu file:// chi co tren Master (se bao loi tren Worker) ==="
cp ~/spark-3.5.3/input.txt /tmp/only_master_input.txt
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \
  /home/hadoopuser/wordCount.py file:///tmp/only_master_input.txt
