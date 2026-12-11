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

spark = SparkSession.builder.master("local[*]").appName("BT06").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, _, _, train, test, max_bins = load_prepared(spark)

ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
ev_f1 = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="f1")
ev_prec = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedPrecision")
ev_rec = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedRecall")

pred_dt = DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=max_bins, seed=42).fit(train).transform(test)
pred_rf = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=max_bins, seed=42).fit(train).transform(test)

print(f"{'Mo hinh':<18} | {'Accuracy':<10} | {'F1':<10} | {'WeightedPrec':<13} | {'WeightedRec':<12}")
print("-" * 72)
for name, p in [("Decision Tree", pred_dt), ("Random Forest", pred_rf)]:
    print(f"{name:<18} | {ev_acc.evaluate(p):<10.4f} | {ev_f1.evaluate(p):<10.4f} | {ev_prec.evaluate(p):<13.4f} | {ev_rec.evaluate(p):<12.4f}")
spark.stop()
