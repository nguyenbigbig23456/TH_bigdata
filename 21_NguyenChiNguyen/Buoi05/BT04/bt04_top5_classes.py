import os, sys, time
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler, OneHotEncoder, StandardScaler, Imputer
from pyspark.ml.classification import DecisionTreeClassifier, RandomForestClassifier, LogisticRegression, GBTClassifier, RandomForestClassificationModel
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, BinaryClassificationEvaluator, RegressionEvaluator
from pyspark.ml.tuning import ParamGridBuilder, CrossValidator

CSV_PATH = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05\vidu\amazon_metadata.csv"

spark = SparkSession.builder.master("local[*]").appName("BT04").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df = spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH).select("price", "salesRank", "brand", "categories").na.drop()
ev = MulticlassClassificationEvaluator(labelCol="label", metricName="accuracy")

def run_dt(data_df):
    tr, te = data_df.randomSplit([0.8, 0.2], seed=42)
    mb = max(32, tr.select("brand").distinct().count() + 1)
    pipe = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
        DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=mb, seed=42),
    ]).fit(tr)
    return ev.evaluate(pipe.transform(te))

acc_all = run_dt(df)
top5 = [r["categories"] for r in df.groupBy("categories").count().orderBy(F.desc("count")).limit(5).collect()]
acc_top5 = run_dt(df.filter(F.col("categories").isin(top5)))
print(f"DT Accuracy (toan bo 10 lop): {acc_all:.4f}")
print(f"DT Accuracy (chi Top 5 lop) : {acc_top5:.4f}")
spark.stop()
