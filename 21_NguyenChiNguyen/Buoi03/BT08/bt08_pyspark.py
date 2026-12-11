# Bài tập 8 - Buổi 03: Mã chạy trong PySpark tương tác trên cụm
# Mở bằng: $SPARK_HOME/bin/pyspark --master spark://hadoop-master:7077

rdd = sc.textFile("/home/hadoopuser/spark-3.5.3/input.txt")
so_dong = rdd.count()
so_tu = rdd.flatMap(lambda line: line.split()).count()
print("Số dòng:", so_dong)
print("Số từ:", so_tu)
