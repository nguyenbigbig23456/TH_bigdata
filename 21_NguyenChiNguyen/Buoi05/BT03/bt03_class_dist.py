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

spark = SparkSession.builder.master("local[*]").appName("BT03").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
df = spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH).select("price", "salesRank", "brand", "categories").na.drop()
print("So gia tri categories khac nhau:", df.select("categories").distinct().count())
print("So gia tri brand khac nhau     :", df.select("brand").distinct().count())
df.groupBy("categories").count().orderBy(F.desc("count")).show(10, truncate=False)
spark.stop()
