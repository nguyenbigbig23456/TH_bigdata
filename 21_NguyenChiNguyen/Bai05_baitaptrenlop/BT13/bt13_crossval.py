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

spark = SparkSession.builder.master("local[*]").appName("BT13").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, _, _, train, test, max_bins = load_prepared(spark)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")

t0 = time.time()
rf = RandomForestClassifier(labelCol="label", featuresCol="features", maxBins=max_bins, seed=42)
grid = ParamGridBuilder().addGrid(rf.numTrees, [20, 50]).addGrid(rf.maxDepth, [5, 10]).build()
cv_model = CrossValidator(estimator=rf, estimatorParamMaps=grid, evaluator=ev_acc, numFolds=3, seed=42).fit(train)
elapsed = time.time() - t0
best_m = cv_model.bestModel
print(f"avgMetrics    : {[round(x, 4) for x in cv_model.avgMetrics]}")
print(f"Best numTrees : {best_m.getNumTrees} | Best maxDepth: {best_m.getOrDefault('maxDepth')}")
print(f"Test Accuracy : {ev_acc.evaluate(cv_model.transform(test)):.4f} | Time: {elapsed:.2f}s")
spark.stop()
