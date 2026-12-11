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

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

spark = SparkSession.builder.master("local[*]").appName("BT18").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, train_df, test_df, train, test, max_bins = load_prepared(spark)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")

acc_dt = ev_acc.evaluate(DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=max_bins, seed=42).fit(train).transform(test))
acc_rf = ev_acc.evaluate(RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=max_bins, seed=42).fit(train).transform(test))
acc_lr = ev_acc.evaluate(LogisticRegression(labelCol="label", featuresCol="features", maxIter=20).fit(train).transform(test))
lr_pipe = Pipeline(stages=[
    StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    OneHotEncoder(inputCols=["brandIndex"], outputCols=["brandVec"]),
    VectorAssembler(inputCols=["price", "salesRank"], outputCol="numRaw"),
    StandardScaler(inputCol="numRaw", outputCol="numZ", withMean=True, withStd=True),
    VectorAssembler(inputCols=["numZ", "brandVec"], outputCol="features"),
    LogisticRegression(labelCol="label", featuresCol="features", maxIter=50),
]).fit(train_df)
acc_lrz = ev_acc.evaluate(lr_pipe.transform(test_df))

try:
    GBTClassifier(labelCol="label", featuresCol="features", maxIter=10, maxBins=max_bins, seed=42).fit(train)
except Exception as e:
    print("Loi GBT tren nhan nhieu lop:", str(e).splitlines()[0])

comp_df = spark.createDataFrame([
    ("Decision Tree", float(acc_dt)),
    ("Random Forest", float(acc_rf)),
    ("Logistic Regression", float(acc_lr)),
    ("LR (Z-score+OneHot)", float(acc_lrz)),
    ("GBT (Multi-class)", None),
], "Model string, Accuracy double")
comp_df.show(truncate=False)

pdf = comp_df.toPandas().fillna(0.0)
plt.figure(figsize=(9, 4.5))
plt.bar(pdf["Model"], pdf["Accuracy"], color=["#2563EB", "#16A34A", "#F59E0B", "#7C3AED", "#9CA3AF"])
plt.ylim(0, 1.0)
plt.title("So sánh Accuracy của các mô hình phân loại")
plt.tight_layout()
plt.savefig(r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05\BT18\bt18_2.png", dpi=150)
print("Da luu bieu do tai BT18/bt18_2.png")
spark.stop()
