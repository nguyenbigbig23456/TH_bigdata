#!/usr/bin/env bash
export HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop

echo "=== 1. Chay --master yarn --deploy-mode client ==="
$SPARK_HOME/bin/spark-submit --master yarn --deploy-mode client \
  /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt

echo ""
echo "=== 2. Chay --master yarn --deploy-mode cluster ==="
$SPARK_HOME/bin/spark-submit --master yarn --deploy-mode cluster \
  /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt
