import os
import re
import sys
from pyspark.sql import SparkSession

# Bài tập 15: Chỉ mục ngược (Inverted Index) dùng wholeTextFiles
folder = sys.argv[1] if len(sys.argv) > 1 else "/data/text"

spark = SparkSession.builder.appName("BT15_InvertedIndex").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# wholeTextFiles trả về RDD gồm (đường_dẫn_tệp, toàn_bộ_nội_dung)
files_rdd = spark.sparkContext.wholeTextFiles(folder)
num_files = files_rdd.count()

word_file_pairs = (
    files_rdd.flatMap(
        lambda item: [
            (word, os.path.basename(item[0]))
            for word in re.findall(r"\w+", item[1].lower(), flags=re.UNICODE)
        ]
    )
    .distinct()
)

inverted_index = (
    word_file_pairs.groupByKey()
                   .mapValues(lambda vals: sorted(list(vals)))
                   .sortByKey()
)

print(f"=== CHỈ MỤC NGƯỢC (TỔNG SỐ TỆP: {num_files}) ===")
for word, file_list in inverted_index.collect():
    print(f"  {word:<15} -> {file_list}")

common_words = inverted_index.filter(lambda item: len(item[1]) == num_files).collect()
print(f"\n=== CÁC TỪ XUẤT HIỆN TRONG CẢ {num_files} TỆP ===")
for word, file_list in common_words:
    print(f"  {word:<15} -> {file_list}")

spark.stop()
