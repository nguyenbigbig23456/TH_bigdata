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

spark = SparkSession.builder.master("local[*]").appName("BT01").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df_raw = spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH)
df_raw.printSchema()
n_before = df_raw.count()
df_clean = df_raw.select("price", "salesRank", "brand", "categories").na.drop()
n_after = df_clean.count()
pct_drop = 100.0 * (n_before - n_after) / n_before
print(f"Truoc na.drop(): {n_before} | Sau na.drop(): {n_after} | Bi loai: {n_before - n_after} ({pct_drop:.2f}%)")
spark.stop()
