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

spark = SparkSession.builder.master("local[*]").appName("BT21").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, _, _, train, test, _ = load_prepared(spark)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
ev_f1 = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="f1")
ev_rec = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedRecall")

total_tr = train.count()
n_cls = train.select("label").distinct().count()
cls_cnts = train.groupBy("label").count().withColumn("w", F.lit(float(total_tr)) / (F.lit(float(n_cls)) * F.col("count")))
train_w = train.join(cls_cnts.select("label", "w"), on="label", how="left")

p_nw = LogisticRegression(labelCol="label", featuresCol="features", maxIter=30).fit(train).transform(test)
p_ww = LogisticRegression(labelCol="label", featuresCol="features", weightCol="w", maxIter=30).fit(train_w).transform(test)
print(f"Khong trong so : Acc={ev_acc.evaluate(p_nw):.4f} | F1={ev_f1.evaluate(p_nw):.4f} | WeightedRecall={ev_rec.evaluate(p_nw):.4f}")
print(f"Co weightCol   : Acc={ev_acc.evaluate(p_ww):.4f} | F1={ev_f1.evaluate(p_ww):.4f} | WeightedRecall={ev_rec.evaluate(p_ww):.4f}")
spark.stop()
