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

spark = SparkSession.builder.master("local[*]").appName("BT11").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df, train_df, test_df, _, _, max_bins = load_prepared(spark)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")

# (a) Cach SAI: fit tren toan bo df roi moi chia
prep_leak = Pipeline(stages=[
    StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
]).fit(df)
tr_l, te_l = prep_leak.transform(df).randomSplit([0.8, 0.2], seed=42)
mb_l = max(32, df.select("brand").distinct().count() + 1)
acc_leak = ev_acc.evaluate(RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_l, seed=42).fit(tr_l).transform(te_l))

# (b) Cach DUNG: chia truoc -> 1 Pipeline fit tren train_df
pipe_ok = Pipeline(stages=[
    StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
    RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=max_bins, seed=42),
]).fit(train_df)
acc_ok = ev_acc.evaluate(pipe_ok.transform(test_df))

train_brands = set(r["brand"] for r in train_df.select("brand").distinct().collect())
unseen = test_df.filter(~F.col("brand").isin(list(train_brands))).count()
print(f"(a) Cach SAI  (ro ri du lieu) : Accuracy = {acc_leak:.4f}")
print(f"(b) Cach DUNG (Pipeline)      : Accuracy = {acc_ok:.4f}")
print(f"(c) So dong test co brand moi : {unseen}")
spark.stop()
