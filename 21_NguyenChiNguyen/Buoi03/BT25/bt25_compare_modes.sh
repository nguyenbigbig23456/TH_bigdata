#!/usr/bin/env bash
for mode in "local[*]" "spark://hadoop-master:7077" "yarn"; do
  echo "=== Che do: $mode ==="
  t1=$(date +%s.%N)
  if [ "$mode" = "local[*]" ]; then
    $SPARK_HOME/bin/spark-submit --master "$mode" /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt | head -n 5
  else
    $SPARK_HOME/bin/spark-submit --master "$mode" /home/hadoopuser/wordCount.py hdfs:///user/hadoopuser/input/input.txt | head -n 5
  fi
  t2=$(date +%s.%N)
  python3 -c "print(f'--> Thoi gian ($mode): {float($t2) - float($t1):.2f} giay')"
done
