from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col, count as spark_count

spark = SparkSession.builder.appName('WordCount').getOrCreate()

# Đường dẫn thư mục trên Windows
data_path = 'C:/Users/Administrator/Desktop/data/wordcount'
out_path = 'C:/Users/Administrator/Desktop/data/wordcount_out'

# RDD API
rdd = spark.sparkContext.textFile(data_path)
counts_rdd = (rdd.flatMap(lambda line: line.split())
                  .map(lambda w: (w.lower(), 1))
                  .reduceByKey(lambda a,b: a+b))
print('=== Top via RDD ===')
for w,c in counts_rdd.takeOrdered(10, key=lambda x: -x[1]):
    print(w, c)

# DataFrame API
df = spark.read.text(data_path)
words = explode(split(col('value'), '\\s+')).alias('word')
wc_df = (df.select(lower(words).alias('word'))
           .groupBy('word').agg(spark_count('*').alias('cnt'))
           .orderBy(col('cnt').desc()))
wc_df.show(10, truncate=False)

# Lưu kết quả ra CSV
wc_df.coalesce(1).write.mode('overwrite').option('header', True).csv(out_path)
print('Saved to ' + out_path)

spark.stop()