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

spark = SparkSession.builder.master("local[*]").appName("BT23").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, train_df, test_df, _, _, max_bins = load_prepared(spark)
prep_reg = Pipeline(stages=[
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    VectorAssembler(inputCols=["salesRank", "brandIndex"], outputCol="reg_features"),
]).fit(train_df)
tr_r, te_r = prep_reg.transform(train_df).cache(), prep_reg.transform(test_df).cache()
ev_rmse = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="rmse")
ev_mae = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="mae")
ev_r2 = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="r2")

mean_p = tr_r.select(F.avg("price")).collect()[0][0]
for name, p in [
    ("Baseline (Mean)", te_r.withColumn("prediction", F.lit(float(mean_p)))),
    ("LinearRegression", LinearRegression(labelCol="price", featuresCol="reg_features", maxIter=30).fit(tr_r).transform(te_r)),
    ("RandomForestRegressor", RandomForestRegressor(labelCol="price", featuresCol="reg_features", numTrees=20, maxBins=max_bins, seed=42).fit(tr_r).transform(te_r)),
]:
    print(f"{name:<22} | RMSE={ev_rmse.evaluate(p):.2f} | MAE={ev_mae.evaluate(p):.2f} | R2={ev_r2.evaluate(p):.4f}")
spark.stop()
