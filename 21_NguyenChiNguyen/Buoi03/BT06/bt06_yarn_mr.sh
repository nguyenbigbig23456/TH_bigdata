#!/usr/bin/env bash
hdfs dfs -rm -r -f /user/hadoopuser/out_mr
yarn jar "$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.3.6.jar" \
  wordcount /user/hadoopuser/input /user/hadoopuser/out_mr
echo "=== KET QUA WORDCOUNT MAPREDUCE ==="
hdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000
