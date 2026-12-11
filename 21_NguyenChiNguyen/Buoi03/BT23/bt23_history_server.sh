#!/usr/bin/env bash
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
