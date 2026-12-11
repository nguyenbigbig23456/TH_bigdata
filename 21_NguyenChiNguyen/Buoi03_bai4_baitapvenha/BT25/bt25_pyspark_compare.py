import time
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Bài tập 25: Viết lại Bài 3 (5 hãng có ArrDelay trung bình thấp nhất) bằng PySpark DataFrame
spark = SparkSession.builder.appName("BT25_ComparePigVsSpark").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

t0 = time.time()
df = spark.read.csv(
    "hdfs:///dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv",
    header=True,
    nullValue="NA"
)
valid = df.select(
    F.col("UniqueCarrier").alias("Carrier"),
    F.col("ArrDelay").cast("int").alias("ArrDelay"),
    F.col("DepDelay").cast("int").alias("DepDelay")
).filter(F.col("ArrDelay").isNotNull() & F.col("DepDelay").isNotNull())

best5 = (
    valid.groupBy("Carrier")
         .agg(
             F.round(F.avg("ArrDelay"), 2).alias("AvgArr"),
             F.count("*").alias("NFlights")
         )
         .orderBy(F.asc("AvgArr"))
         .limit(5)
)
best5.show()
print(f"--> Thời gian chạy PySpark DataFrame: {time.time() - t0:.2f} giây")
spark.stop()
