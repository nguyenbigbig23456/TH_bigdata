import os, sys, time, statistics
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
os.environ["HADOOP_HOME"] = r"C:\hadoop"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler, OneHotEncoder, StandardScaler, Imputer
from pyspark.ml.classification import (
    DecisionTreeClassifier, RandomForestClassifier,
    LogisticRegression, GBTClassifier, RandomForestClassificationModel
)
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from pyspark.ml.evaluation import (
    MulticlassClassificationEvaluator, BinaryClassificationEvaluator, RegressionEvaluator
)
from pyspark.ml.tuning import ParamGridBuilder, CrossValidator

CSV_PATH = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05\vidu\amazon_metadata.csv"

def load_prepared(spark, seed=42):
    df = (spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH)
          .select("price", "salesRank", "brand", "categories").na.drop())
    train_df, test_df = df.randomSplit([0.8, 0.2], seed=seed)
    prep = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
    ]).fit(train_df)
    train = prep.transform(train_df).cache()
    test = prep.transform(test_df).cache()
    max_bins = max(32, train_df.select("brand").distinct().count() + 1)
    return df, train_df, test_df, train, test, max_bins

spark = SparkSession.builder.master("local[*]").appName("BT09").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, train_df, test_df, train, test, _ = load_prepared(spark)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")

m_raw = LogisticRegression(labelCol="label", featuresCol="features", maxIter=20).fit(train)
acc_raw = ev_acc.evaluate(m_raw.transform(test))

scaler = StandardScaler(inputCol="features", outputCol="scaledFeatures", withStd=True, withMean=False).fit(train)
m_sc = LogisticRegression(labelCol="label", featuresCol="scaledFeatures", maxIter=20).fit(scaler.transform(train))
acc_sc = ev_acc.evaluate(m_sc.transform(scaler.transform(test)))

lr_pipe = Pipeline(stages=[
    StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    OneHotEncoder(inputCols=["brandIndex"], outputCols=["brandVec"]),
    VectorAssembler(inputCols=["price", "salesRank"], outputCol="numRaw"),
    StandardScaler(inputCol="numRaw", outputCol="numZ", withMean=True, withStd=True),
    VectorAssembler(inputCols=["numZ", "brandVec"], outputCol="features"),
    LogisticRegression(labelCol="label", featuresCol="features", maxIter=50),
]).fit(train_df)
acc_zoh = ev_acc.evaluate(lr_pipe.transform(test_df))

print(f"LR features goc                : Accuracy = {acc_raw:.4f} | Iters = {m_raw.summary.totalIterations}")
print(f"LR StandardScaler (withStd)    : Accuracy = {acc_sc:.4f} | Iters = {m_sc.summary.totalIterations}")
print(f"LR Pipeline (Z-score + OneHot) : Accuracy = {acc_zoh:.4f} | Iters = {lr_pipe.stages[-1].summary.totalIterations}")
spark.stop()
