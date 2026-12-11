#!/usr/bin/env bash
$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \
  --executor-memory 512m --total-executor-cores 2 \
  /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt
