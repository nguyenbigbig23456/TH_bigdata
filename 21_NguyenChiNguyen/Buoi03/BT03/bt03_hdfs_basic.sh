#!/usr/bin/env bash
set -x
hdfs dfs -mkdir -p /user/hadoopuser/input
hdfs dfs -put -f ~/spark-3.5.3/input.txt /user/hadoopuser/input/
hdfs dfs -ls /user/hadoopuser/input
hdfs dfs -cat /user/hadoopuser/input/input.txt
hdfs dfs -get -f /user/hadoopuser/input/input.txt ~/input_copy.txt
ls -la ~/input_copy.txt
