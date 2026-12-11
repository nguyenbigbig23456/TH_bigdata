#!/usr/bin/env bash
mkdir -p /tmp/bt20
python3 -c '
line = "Hadoop HDFS YARN and Apache Spark process big data fast across distributed cluster nodes\n"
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
  $SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \
    /home/hadoopuser/wordCount.py "hdfs:///user/hadoopuser/bt20/data_${mb}mb.txt" | head -n 5
  t2=$(date +%s.%N)
  python3 -c "print(f'--> Thoi gian (${mb} MB): {float($t2) - float($t1):.2f} giay')"
done
rm -rf /tmp/bt20
