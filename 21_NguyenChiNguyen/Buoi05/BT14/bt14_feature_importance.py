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

spark = SparkSession.builder.master("local[*]").appName("BT14").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
_, _, _, train, test, max_bins = load_prepared(spark)
ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")

model_rf = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=max_bins, seed=42).fit(train)
acc_full = ev_acc.evaluate(model_rf.transform(test))
fi = model_rf.featureImportances.toArray().tolist()
print(f"Feature Importances -> price: {fi[0]:.4f}, salesRank: {fi[1]:.4f}, brandIndex: {fi[2]:.4f}")
print(f"Day du 3 dac trung : Accuracy = {acc_full:.4f}")
for label, cols in [("Bo price", ["salesRank", "brandIndex"]), ("Bo salesRank", ["price", "brandIndex"]), ("Bo brandIndex", ["price", "salesRank"])]:
    va = VectorAssembler(inputCols=cols, outputCol="f_sub")
    m = RandomForestClassifier(labelCol="label", featuresCol="f_sub", numTrees=20, maxBins=max_bins, seed=42).fit(va.transform(train))
    a = ev_acc.evaluate(m.transform(va.transform(test)))
    print(f"{label:<18} : Accuracy = {a:.4f} (chenh lech: {a - acc_full:+.4f})")
spark.stop()
