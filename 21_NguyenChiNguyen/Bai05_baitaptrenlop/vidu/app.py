import os
import sys
import time

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

def main():
    num_trees = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    csv_path = sys.argv[2] if len(sys.argv) > 2 else r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05\vidu\amazon_metadata.csv"

    spark = (SparkSession.builder
             .appName(f"MLlib-local-RF-{num_trees}")
             .master("local[*]")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")

    t0 = time.time()
    df = spark.read.option("header", True).option("inferSchema", True).csv(csv_path)
    df = df.select("price", "salesRank", "brand", "categories").na.drop()

    train_df, test_df = df.randomSplit([0.8, 0.2], seed=42)
    prep = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
    ]).fit(train_df)

    train = prep.transform(train_df).select("features", "label").cache()
    test = prep.transform(test_df).select("features", "label")

    max_bins = max(32, train_df.select("brand").distinct().count() + 1)
    model = RandomForestClassifier(
        labelCol="label", featuresCol="features",
        numTrees=num_trees, maxBins=max_bins, seed=42
    ).fit(train)

    pred = model.transform(test)
    evaluator = MulticlassClassificationEvaluator(labelCol="label", metricName="accuracy")
    acc = evaluator.evaluate(pred)
    dt = time.time() - t0
    print(f"numTrees={num_trees} | Accuracy: {acc:.4f} | Time: {dt:.2f}s")
    spark.stop()

if __name__ == "__main__":
    main()
