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

spark = SparkSession.builder.master("local[*]").appName("BT12").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df = (spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH)
      .select("price", "salesRank", "brand", "categories").na.drop())
median_price = df.approxQuantile("price", [0.5], 0.001)[0]
df_bin = df.withColumn("label", F.when(F.col("price") >= median_price, 1.0).otherwise(0.0))
tr_b, te_b = df_bin.randomSplit([0.8, 0.2], seed=42)
mb_b = max(32, tr_b.select("brand").distinct().count() + 1)
prep_b = Pipeline(stages=[
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    VectorAssembler(inputCols=["salesRank", "brandIndex"], outputCol="features"),
]).fit(tr_b)
tr_bt, te_bt = prep_b.transform(tr_b).cache(), prep_b.transform(te_b).cache()

ev_auc = BinaryClassificationEvaluator(labelCol="label", metricName="areaUnderROC")
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
print(f"Trung vi price: {median_price:.2f} USD")
for name, clf in [
    ("Decision Tree", DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=mb_b, seed=42)),
    ("Random Forest", RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_b, seed=42)),
    ("Logistic Regression", LogisticRegression(labelCol="label", featuresCol="features", maxIter=20)),
    ("Gradient Boosted Trees", GBTClassifier(labelCol="label", featuresCol="features", maxIter=15, maxBins=mb_b, seed=42)),
]:
    p = clf.fit(tr_bt).transform(te_bt)
    print(f"{name:<24} | AUC = {ev_auc.evaluate(p):.4f} | Accuracy = {ev_acc.evaluate(p):.4f}")
spark.stop()
