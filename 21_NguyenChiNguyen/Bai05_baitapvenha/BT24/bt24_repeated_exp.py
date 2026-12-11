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

spark = SparkSession.builder.master("local[*]").appName("BT24").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
seeds = [42, 7, 2024, 100, 999]
res = {"Decision Tree": [], "Random Forest": [], "Logistic Regression": []}
for sd in seeds:
    _, _, _, tr, te, mb = load_prepared(spark, seed=sd)
    res["Decision Tree"].append(ev_acc.evaluate(DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=mb, seed=sd).fit(tr).transform(te)))
    res["Random Forest"].append(ev_acc.evaluate(RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb, seed=sd).fit(tr).transform(te)))
    res["Logistic Regression"].append(ev_acc.evaluate(LogisticRegression(labelCol="label", featuresCol="features", maxIter=20).fit(tr).transform(te)))
for name, vals in res.items():
    print(f"{name:<20} | Mean={statistics.mean(vals):.4f} +/- {statistics.stdev(vals):.4f}")
spark.stop()
