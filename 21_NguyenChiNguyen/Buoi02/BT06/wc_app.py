import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, col

if len(sys.argv) != 3:
    print("Cách dùng: wc_app.py <thu_muc_vao> <thu_muc_ra>", file=sys.stderr)
    sys.exit(1)

inp, out = sys.argv[1], sys.argv[2]

spark = SparkSession.builder.appName("WordCountApp").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df = spark.read.text(inp)

# [^\p{L}\p{N}]+ : tách theo mọi ký tự không phải chữ/số, giữ nguyên chữ tiếng Việt có dấu
wc = (
    df.select(explode(split(lower(col("value")), r"[^\p{L}\p{N}]+")).alias("word"))
      .filter(col("word") != "")
      .groupBy("word")
      .count()
      .orderBy(col("count").desc())
)

wc.show(10)
wc.write.mode("overwrite").csv(out, header=True)
spark.stop()
