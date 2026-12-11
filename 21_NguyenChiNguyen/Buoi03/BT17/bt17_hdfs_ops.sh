#!/usr/bin/env bash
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
