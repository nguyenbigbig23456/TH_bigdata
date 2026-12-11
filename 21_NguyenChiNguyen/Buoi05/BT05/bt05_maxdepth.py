import os, sys, time
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler, OneHotEncoder, StandardScaler, Imputer
from pyspark.ml.classification import DecisionTreeClassifier, RandomForestClassifier, LogisticRegression, GBTClassifier, RandomForestClassificationModel
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, BinaryClassificationEvaluator, RegressionEvaluator
from pyspark.ml.tuning import ParamGridBuilder, CrossValidator

CSV_PATH = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05\vidu\amazon_metadata.csv"

spark = SparkSession.builder.master("local[*]").appName("BT05").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df = spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH).select("price", "salesRank", "brand", "categories").na.drop()
tr_df, te_df = df.randomSplit([0.8, 0.2], seed=42)
prep = Pipeline(stages=[
    StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
    StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
    VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
]).fit(tr_df)
train, test = prep.transform(tr_df).cache(), prep.transform(te_df)
mb = max(32, tr_df.select("brand").distinct().count() + 1)
ev = MulticlassClassificationEvaluator(labelCol="label", metricName="accuracy")
for d in [3, 5, 10]:
    m = DecisionTreeClassifier(labelCol="label", featuresCol="features", maxDepth=d, maxBins=mb, seed=42).fit(train)
    print(f"maxDepth={d:<2} | Train Acc={ev.evaluate(m.transform(train)):.4f} | Test Acc={ev.evaluate(m.transform(test)):.4f}")
spark.stop()
