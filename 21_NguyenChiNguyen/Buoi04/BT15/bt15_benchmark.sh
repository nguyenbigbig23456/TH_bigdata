#!/usr/bin/env bash
# Bài tập 15: Đánh giá hiệu năng Pig (local 1 năm, mapreduce 1 năm, mapreduce 10 năm, default_parallel 4)
echo "=== (a) pig -x local tren du lieu 1 nam (1987.csv) ==="
t1=$(date +%s.%N)
pig -x local -param INPUT=/home/hadoopuser/Desktop/1987.csv ~/buoi04_pig/bt15_query.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (a) local 1 nam: {float($t2)-float($t1):.2f} giay')"

echo "=== (b) pig -x mapreduce tren du lieu 1 nam ==="
t1=$(date +%s.%N)
pig -x mapreduce -param INPUT=/dataexpo/1987.csv ~/buoi04_pig/bt15_query.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (b) mapreduce 1 nam: {float($t2)-float($t1):.2f} giay')"

echo "=== (c) pig -x mapreduce tren du lieu 10 nam (mac dinh) ==="
t1=$(date +%s.%N)
pig -x mapreduce ~/buoi04_pig/bt15_query.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (c) mapreduce 10 nam (mac dinh): {float($t2)-float($t1):.2f} giay')"

echo "=== (d) pig -x mapreduce tren du lieu 10 nam (SET default_parallel 4) ==="
t1=$(date +%s.%N)
pig -x mapreduce -param PARALLEL=4 ~/buoi04_pig/bt15_query_p4.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (d) mapreduce 10 nam (default_parallel 4): {float($t2)-float($t1):.2f} giay')"
