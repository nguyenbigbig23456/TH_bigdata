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

spark = SparkSession.builder.master("local[*]").appName("BT22").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df_raw = spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH)
df_imp = (df_raw.select(F.col("price").cast("double").alias("price"),
                        F.col("salesRank").cast("double").alias("salesRank"),
                        "brand", "categories")
          .filter(F.col("categories").isNotNull() & F.col("brand").isNotNull()))
tr_i, te_i = df_imp.randomSplit([0.8, 0.2], seed=42)
mb_i = max(32, tr_i.select("brand").distinct().count() + 1)
pipe = Pipeline(stages=[
    Imputer(strategy="median", inputCols=["price", "salesRank"], outputCols=["price_imp", "rank_imp"]),
    StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    VectorAssembler(inputCols=["price_imp", "rank_imp", "brandIndex"], outputCol="features"),
    RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_i, seed=42),
]).fit(tr_i)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
print(f"So dong giu lai (Imputer): {df_imp.count()} | RF Accuracy: {ev_acc.evaluate(pipe.transform(te_i)):.4f}")
spark.stop()
