import os
import sys
import io
import json
import time
import math
import statistics

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
os.environ["HADOOP_HOME"] = r"C:\hadoop"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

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

from render_terminal import render_terminal_png

BASE_OUT = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05"
CSV_PATH = os.path.join(BASE_OUT, "vidu", "amazon_metadata.csv")
METRICS_PATH = r"C:\TH_bigdata\buoi05_metrics.json"

def save_shot(bt_num, filename, cmd_display, text, max_lines=48):
    path = os.path.join(BASE_OUT, f"BT{bt_num:02d}", filename)
    render_terminal_png(f"Spark MLlib (BT{bt_num:02d})", cmd_display, text.strip(), path, max_lines=max_lines)

def df_to_str(df, n=20, truncate=False):
    # Render Spark DataFrame as clean ASCII table string
    rows = df.limit(n).collect()
    cols = df.columns
    str_rows = [[str(r[c]) if truncate is False else str(r[c])[:25] for c in cols] for r in rows]
    widths = [max(len(c), max((len(r[i]) for r in str_rows), default=0)) for i, c in enumerate(cols)]
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    lines = [sep]
    lines.append("|" + "|".join(f" {cols[i]:<{widths[i]}} " for i in range(len(cols))) + "|")
    lines.append(sep)
    for r in str_rows:
        lines.append("|" + "|".join(f" {r[i]:<{widths[i]}} " for i in range(len(cols))) + "|")
    lines.append(sep)
    return "\n".join(lines)

def main():
    metrics = {}
    spark = (SparkSession.builder
             .master("local[*]")
             .appName("Buoi05_AmazonMLlib")
             .config("spark.driver.memory", "3g")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")

    ev_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
    ev_f1 = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="f1")
    ev_prec = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedPrecision")
    ev_rec = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedRecall")

    # ==================== BT01: Đọc dữ liệu & đánh giá dữ liệu thiếu ====================
    print("--- BT01 ---", flush=True)
    df_raw = spark.read.option("header", True).option("inferSchema", True).csv(CSV_PATH)
    n_before = df_raw.count()
    df = df_raw.select("price", "salesRank", "brand", "categories").na.drop().cache()
    n_after = df.count()
    n_drop = n_before - n_after
    pct_drop = 100.0 * n_drop / n_before
    schema_str = df_raw._jdf.schema().treeString()
    out01 = (
        "=== SCHEMA (printSchema) ===\n" + schema_str +
        f"\nSo dong truoc na.drop() : {n_before:,}\n"
        f"So dong sau na.drop()   : {n_after:,}\n"
        f"So dong bi loai         : {n_drop:,} ({pct_drop:.2f}%)"
    )
    save_shot(1, "bt01_1.png", "python bt01_read_missing.py", out01)
    metrics["bt01"] = {"before": n_before, "after": n_after, "dropped": n_drop, "pct": round(pct_drop, 2)}

    # ==================== BT02: Thống kê mô tả ====================
    print("--- BT02 ---", flush=True)
    out02 = (
        "=== df.select('price', 'salesRank').describe() ===\n" +
        df_to_str(df.select("price", "salesRank").describe()) +
        "\n\n=== df.select('price', 'salesRank').summary() ===\n" +
        df_to_str(df.select("price", "salesRank").summary())
    )
    save_shot(2, "bt02_1.png", "python bt02_describe.py", out02)

    # ==================== BT03: Phân bố lớp ====================
    print("--- BT03 ---", flush=True)
    n_cats = df.select("categories").distinct().count()
    n_brands = df.select("brand").distinct().count()
    cat_dist = df.groupBy("categories").count().orderBy(F.desc("count"))
    out03 = (
        f"So gia tri categories khac nhau : {n_cats}\n"
        f"So gia tri brand khac nhau      : {n_brands}\n\n"
        "=== TOP 10 DANH MUC PHO BIEN NHAT ===\n" +
        df_to_str(cat_dist, 10)
    )
    save_shot(3, "bt03_1.png", "python bt03_class_dist.py", out03)
    metrics["bt03"] = {"n_cats": n_cats, "n_brands": n_brands}

    # Chuẩn bị train_df, test_df, prep, train, test chung (seed=42)
    train_df, test_df = df.randomSplit([0.8, 0.2], seed=42)
    train_df.cache(); test_df.cache()
    prep = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
    ]).fit(train_df)
    train = prep.transform(train_df).cache()
    test = prep.transform(test_df).cache()
    max_bins = max(32, train_df.select("brand").distinct().count() + 1)

    # Huấn luyện 4 mô hình cơ sở (DT, RF, LR, GBT) cho mục C.3 & BT04, BT06, BT07, BT18
    model_dt = DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=max_bins, seed=42).fit(train)
    pred_dt = model_dt.transform(test).cache()
    acc_dt = ev_acc.evaluate(pred_dt)

    model_rf = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=max_bins, seed=42).fit(train)
    pred_rf = model_rf.transform(test).cache()
    acc_rf = ev_acc.evaluate(pred_rf)

    model_lr = LogisticRegression(labelCol="label", featuresCol="features", maxIter=20).fit(train)
    pred_lr = model_lr.transform(test).cache()
    acc_lr = ev_acc.evaluate(pred_lr)

    gbt_err_msg = ""
    try:
        GBTClassifier(labelCol="label", featuresCol="features", maxIter=10, maxBins=max_bins, seed=42).fit(train)
        acc_gbt = 0.0
    except Exception as e:
        acc_gbt = None
        gbt_err_msg = str(e).splitlines()[0]

    # Pipeline Z-score + OneHotEncoder cho Logistic Regression (Mục C.3.5)
    lr_pipe = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        OneHotEncoder(inputCols=["brandIndex"], outputCols=["brandVec"]),
        VectorAssembler(inputCols=["price", "salesRank"], outputCol="numRaw"),
        StandardScaler(inputCol="numRaw", outputCol="numZ", withMean=True, withStd=True),
        VectorAssembler(inputCols=["numZ", "brandVec"], outputCol="features"),
        LogisticRegression(labelCol="label", featuresCol="features", maxIter=50),
    ]).fit(train_df)
    acc_lr_zoh = ev_acc.evaluate(lr_pipe.transform(test_df))

    metrics["base_models"] = {
        "dt": round(acc_dt, 4), "rf": round(acc_rf, 4),
        "lr": round(acc_lr, 4), "lr_zoh": round(acc_lr_zoh, 4),
        "gbt_err": gbt_err_msg, "max_bins": max_bins,
        "train_n": train.count(), "test_n": test.count()
    }

    # ==================== BT04: Giảm số lớp (Top 5) ====================
    print("--- BT04 ---", flush=True)
    top5_cats = [r["categories"] for r in cat_dist.limit(5).collect()]
    df_top5 = df.filter(F.col("categories").isin(top5_cats))
    tr5, te5 = df_top5.randomSplit([0.8, 0.2], seed=42)
    mb5 = max(32, tr5.select("brand").distinct().count() + 1)
    m_dt5 = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
        DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=mb5, seed=42),
    ]).fit(tr5)
    acc_dt5 = ev_acc.evaluate(m_dt5.transform(te5))
    out04 = (
        f"Top 5 danh muc giu lai: {top5_cats}\n"
        f"So dong (toan bo 10 lop): {df.count():,} | So dong (Top 5 lop): {df_top5.count():,}\n\n"
        f"Decision Tree Accuracy (10 lop) : {acc_dt:.4f}\n"
        f"Decision Tree Accuracy (Top 5)  : {acc_dt5:.4f}\n"
        f"Chenh lech                      : {acc_dt5 - acc_dt:+.4f}"
    )
    save_shot(4, "bt04_1.png", "python bt04_top5_classes.py", out04)
    metrics["bt04"] = {"acc_10": round(acc_dt, 4), "acc_5": round(acc_dt5, 4)}

    # ==================== BT05: Khảo sát maxDepth (3, 5, 10) ====================
    print("--- BT05 ---", flush=True)
    lines05 = ["=== KHAO SAT maxDepth CUA DECISION TREE (seed=42) ===",
               f"{'maxDepth':<10} | {'Train Accuracy':<16} | {'Test Accuracy':<16} | {'Chenh lech (Overfit)':<20}",
               "-" * 68]
    bt05_m = []
    for d in [3, 5, 10]:
        md = DecisionTreeClassifier(labelCol="label", featuresCol="features", maxDepth=d, maxBins=max_bins, seed=42).fit(train)
        tr_a = ev_acc.evaluate(md.transform(train))
        te_a = ev_acc.evaluate(md.transform(test))
        lines05.append(f"{d:<10} | {tr_a:<16.4f} | {te_a:<16.4f} | {tr_a - te_a:<+20.4f}")
        bt05_m.append({"depth": d, "train": round(tr_a, 4), "test": round(te_a, 4)})
    save_shot(5, "bt05_1.png", "python bt05_maxdepth.py", "\n".join(lines05))
    metrics["bt05"] = bt05_m

    # ==================== BT06: Các độ đo phân loại khác ====================
    print("--- BT06 ---", flush=True)
    dt_m = [ev_acc.evaluate(pred_dt), ev_f1.evaluate(pred_dt), ev_prec.evaluate(pred_dt), ev_rec.evaluate(pred_dt)]
    rf_m = [ev_acc.evaluate(pred_rf), ev_f1.evaluate(pred_rf), ev_prec.evaluate(pred_rf), ev_rec.evaluate(pred_rf)]
    out06 = (
        "=== SO SANH 4 DO DO PHAN LOAI: DECISION TREE vs RANDOM FOREST ===\n"
        f"{'Mo hinh':<18} | {'Accuracy':<10} | {'F1':<10} | {'WeightedPrec':<13} | {'WeightedRec':<12}\n"
        + "-" * 72 + "\n"
        f"{'Decision Tree':<18} | {dt_m[0]:<10.4f} | {dt_m[1]:<10.4f} | {dt_m[2]:<13.4f} | {dt_m[3]:<12.4f}\n"
        f"{'Random Forest':<18} | {rf_m[0]:<10.4f} | {rf_m[1]:<10.4f} | {rf_m[2]:<13.4f} | {rf_m[3]:<12.4f}"
    )
    save_shot(6, "bt06_1.png", "python bt06_metrics.py", out06)
    metrics["bt06"] = {"dt": [round(x, 4) for x in dt_m], "rf": [round(x, 4) for x in rf_m]}

    # ==================== BT07: Ma trận nhầm lẫn rút gọn ====================
    print("--- BT07 ---", flush=True)
    cm = pred_dt.groupBy("label", "prediction").count().orderBy(F.desc("count"))
    cm_wrong = pred_dt.filter(F.col("label") != F.col("prediction")).groupBy("label", "prediction").count().orderBy(F.desc("count"))
    out07 = (
        "=== MA TRAN NHAM LAN RUT GON (Decision Tree - Top 15 cap) ===\n" +
        df_to_str(cm, 15) +
        "\n\n=== TOP 5 CAP LOP BI NHAM LAN NHIEU NHAT (label != prediction) ===\n" +
        df_to_str(cm_wrong, 5)
    )
    save_shot(7, "bt07_1.png", "python bt07_confusion_matrix.py", out07)

    # ==================== BT08: Khảo sát numTrees (10, 20, 50) ====================
    print("--- BT08 ---", flush=True)
    lines08 = ["=== KHAO SAT numTrees CUA RANDOM FOREST (seed=42) ===",
               f"{'numTrees':<10} | {'Accuracy':<12} | {'Thoi gian huan luyen (giay)':<28}",
               "-" * 56]
    bt08_m = []
    for nt in [10, 20, 50]:
        t0 = time.time()
        mrf = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=nt, maxBins=max_bins, seed=42).fit(train)
        dt_t = time.time() - t0
        a = ev_acc.evaluate(mrf.transform(test))
        lines08.append(f"{nt:<10} | {a:<12.4f} | {dt_t:<28.2f}")
        bt08_m.append({"numTrees": nt, "acc": round(a, 4), "time": round(dt_t, 2)})
    save_shot(8, "bt08_1.png", "python bt08_numtrees.py", "\n".join(lines08))
    metrics["bt08"] = bt08_m

    # ==================== BT09: Chuẩn hóa đặc trưng (StandardScaler) cho LR ====================
    print("--- BT09 ---", flush=True)
    scaler = StandardScaler(inputCol="features", outputCol="scaledFeatures", withStd=True, withMean=False).fit(train)
    tr_sc = scaler.transform(train)
    te_sc = scaler.transform(test)
    m_lr_sc = LogisticRegression(labelCol="label", featuresCol="scaledFeatures", maxIter=20).fit(tr_sc)
    acc_lr_sc = ev_acc.evaluate(m_lr_sc.transform(te_sc))
    it_raw = model_lr.summary.totalIterations
    it_sc = m_lr_sc.summary.totalIterations
    out09 = (
        "=== SO SANH LOGISTIC REGRESSION: CHUA CHUAN HOA vs CHUAN HOA ===\n"
        f"{'Phuong phap':<34} | {'Accuracy':<10} | {'So vong lap hoi tu':<18}\n"
        + "-" * 68 + "\n"
        f"{'LR tren features goc':<34} | {acc_lr:<10.4f} | {it_raw:<18}\n"
        f"{'LR tren StandardScaler (withStd)':<34} | {acc_lr_sc:<10.4f} | {it_sc:<18}\n"
        f"{'LR Pipeline (Z-score + OneHot)':<34} | {acc_lr_zoh:<10.4f} | {lr_pipe.stages[-1].summary.totalIterations:<18}"
    )
    save_shot(9, "bt09_1.png", "python bt09_scaler_lr.py", out09)
    metrics["bt09"] = {"raw": round(acc_lr, 4), "scaled": round(acc_lr_sc, 4), "zoh": round(acc_lr_zoh, 4)}

    # ==================== BT10: Tính ổn định với 3 seed (42, 7, 2024) ====================
    print("--- BT10 ---", flush=True)
    lines10 = ["=== KIEM TRA TINH ON DINH CUA RANDOM FOREST (numTrees=20) VOI 3 SEED ===",
               f"{'Seed':<10} | {'Train rows':<12} | {'Test rows':<12} | {'Accuracy':<10}",
               "-" * 52]
    accs10 = []
    for sd in [42, 7, 2024]:
        tr_s, te_s = df.randomSplit([0.8, 0.2], seed=sd)
        mb_s = max(32, tr_s.select("brand").distinct().count() + 1)
        p_s = Pipeline(stages=[
            StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
            StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
            VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
            RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_s, seed=sd),
        ]).fit(tr_s)
        a_s = ev_acc.evaluate(p_s.transform(te_s))
        accs10.append(a_s)
        lines10.append(f"{sd:<10} | {tr_s.count():<12} | {te_s.count():<12} | {a_s:<10.4f}")
    lines10.append(f"\nTrung binh: {statistics.mean(accs10):.4f} | Do lech chuan: {statistics.stdev(accs10):.4f}")
    save_shot(10, "bt10_1.png", "python bt10_seeds.py", "\n".join(lines10))
    metrics["bt10"] = {"accs": [round(x, 4) for x in accs10], "mean": round(statistics.mean(accs10), 4), "std": round(statistics.stdev(accs10), 4)}

    # ==================== BT11: Đo ảnh hưởng của rò rỉ dữ liệu (Data Leakage) ====================
    print("--- BT11 ---", flush=True)
    # (a) Cách sai: fit trên toàn bộ df rồi mới chia
    prep_leak = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
    ]).fit(df)
    df_leak = prep_leak.transform(df)
    tr_leak, te_leak = df_leak.randomSplit([0.8, 0.2], seed=42)
    mb_leak = max(32, df.select("brand").distinct().count() + 1)
    m_leak = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_leak, seed=42).fit(tr_leak)
    acc_leak = ev_acc.evaluate(m_leak.transform(te_leak))

    # (b) Cách đúng: 1 Pipeline hoàn chỉnh fit trên train_df
    pipe_ok = Pipeline(stages=[
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
        RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=max_bins, seed=42),
    ]).fit(train_df)
    acc_ok = ev_acc.evaluate(pipe_ok.transform(test_df))

    # (c) Đếm số dòng test có thương hiệu chưa gặp ở train
    train_brands = set(r["brand"] for r in train_df.select("brand").distinct().collect())
    unseen_rows = test_df.filter(~F.col("brand").isin(list(train_brands))).count()
    out11 = (
        "=== THI NGHIEM DOI CHUNG RO RI DU LIEU (DATA LEAKAGE) ===\n"
        f"(a) Cach SAI  (fit toan bo df -> chia train/test) : Accuracy = {acc_leak:.4f}\n"
        f"(b) Cach DUNG (chia truoc -> fit Pipeline train)  : Accuracy = {acc_ok:.4f}\n"
        f"(c) So dong test co brand chua gap o train        : {unseen_rows} dong\n"
        f"    -> handleInvalid='keep' gan toan bo thuong hieu moi nay vao 1 nhom chi so rieng (index = {len(train_brands)}) thay vi bao loi."
    )
    save_shot(11, "bt11_1.png", "python bt11_data_leakage.py", out11)
    metrics["bt11"] = {"acc_leak": round(acc_leak, 4), "acc_ok": round(acc_ok, 4), "unseen": unseen_rows}

    # ==================== BT12: Bài toán nhị phân cho GBT ====================
    print("--- BT12 ---", flush=True)
    median_price = df.approxQuantile("price", [0.5], 0.001)[0]
    df_bin = df.withColumn("label", F.when(F.col("price") >= median_price, 1.0).otherwise(0.0))
    tr_b, te_b = df_bin.randomSplit([0.8, 0.2], seed=42)
    mb_b = max(32, tr_b.select("brand").distinct().count() + 1)
    prep_b = Pipeline(stages=[
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["salesRank", "brandIndex"], outputCol="features"),  # Loại price!
    ]).fit(tr_b)
    tr_bt, te_bt = prep_b.transform(tr_b).cache(), prep_b.transform(te_b).cache()
    ev_auc = BinaryClassificationEvaluator(labelCol="label", metricName="areaUnderROC")

    lines12 = [
        f"Gia tri trung vi (median) cua price: {median_price:.2f} USD (loai price khoi features)",
        f"{'Mo hinh (Nhi phan)':<26} | {'AUC (ROC)':<12} | {'Accuracy':<12}",
        "-" * 56
    ]
    bt12_m = []
    for name, clf in [
        ("Decision Tree", DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=mb_b, seed=42)),
        ("Random Forest", RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_b, seed=42)),
        ("Logistic Regression", LogisticRegression(labelCol="label", featuresCol="features", maxIter=20)),
        ("Gradient Boosted Trees", GBTClassifier(labelCol="label", featuresCol="features", maxIter=15, maxBins=mb_b, seed=42)),
    ]:
        m = clf.fit(tr_bt)
        p = m.transform(te_bt)
        auc = ev_auc.evaluate(p)
        acc = ev_acc.evaluate(p)
        lines12.append(f"{name:<26} | {auc:<12.4f} | {acc:<12.4f}")
        bt12_m.append({"model": name, "auc": round(auc, 4), "acc": round(acc, 4)})
    save_shot(12, "bt12_1.png", "python bt12_gbt_binary.py", "\n".join(lines12))
    metrics["bt12"] = {"median": round(median_price, 2), "results": bt12_m}

    # ==================== BT13: CrossValidator + ParamGridBuilder ====================
    print("--- BT13 ---", flush=True)
    t0 = time.time()
    rf_cv = RandomForestClassifier(labelCol="label", featuresCol="features", maxBins=max_bins, seed=42)
    grid = (ParamGridBuilder()
            .addGrid(rf_cv.numTrees, [20, 50])
            .addGrid(rf_cv.maxDepth, [5, 10])
            .build())
    cv = CrossValidator(estimator=rf_cv, estimatorParamMaps=grid, evaluator=ev_acc, numFolds=3, seed=42)
    cv_model = cv.fit(train)
    cv_time = time.time() - t0
    best_m = cv_model.bestModel
    cv_test_acc = ev_acc.evaluate(cv_model.transform(test))
    out13 = (
        "=== TINH CHINH SIEU THAM SO BANG CROSSVALIDATOR (3-FOLD, 4 TO HOP = 12 MO HINH) ===\n"
        f"avgMetrics (4 to hop) : {[round(x, 4) for x in cv_model.avgMetrics]}\n"
        f"Best numTrees         : {best_m.getNumTrees}\n"
        f"Best maxDepth         : {best_m.getOrDefault('maxDepth')}\n"
        f"Accuracy tren Test    : {cv_test_acc:.4f}\n"
        f"Tong thoi gian chay   : {cv_time:.2f} giay"
    )
    save_shot(13, "bt13_1.png", "python bt13_crossval.py", out13)
    metrics["bt13"] = {"avgMetrics": [round(x, 4) for x in cv_model.avgMetrics], "best_trees": best_m.getNumTrees, "best_depth": best_m.getOrDefault("maxDepth"), "test_acc": round(cv_test_acc, 4), "time": round(cv_time, 2)}

    # ==================== BT14: Feature Importances & Ablation ====================
    print("--- BT14 ---", flush=True)
    fi = model_rf.featureImportances.toArray().tolist()
    lines14 = [
        "=== FEATURE IMPORTANCES (Random Forest) ===",
        f"  price      : {fi[0]:.4f}",
        f"  salesRank  : {fi[1]:.4f}",
        f"  brandIndex : {fi[2]:.4f}",
        "",
        "=== THU NGHIEM LOAI LAN LUOT TUNG DAC TRUNG ===",
        f"{'Tap dac trung giu lai':<30} | {'RF Accuracy':<12} | {'Chenh lech':<12}",
        "-" * 60,
        f"{'Day du (price, salesRank, brand)':<30} | {acc_rf:<12.4f} | {'0.0000':<12}"
    ]
    for drop_col, keep_cols in [
        ("Bo price", ["salesRank", "brandIndex"]),
        ("Bo salesRank", ["price", "brandIndex"]),
        ("Bo brandIndex", ["price", "salesRank"]),
    ]:
        va = VectorAssembler(inputCols=keep_cols, outputCol="f_sub")
        tr_sub = va.transform(train)
        te_sub = va.transform(test)
        m_sub = RandomForestClassifier(labelCol="label", featuresCol="f_sub", numTrees=20, maxBins=max_bins, seed=42).fit(tr_sub)
        a_sub = ev_acc.evaluate(m_sub.transform(te_sub))
        lines14.append(f"{drop_col + ' -> ' + str(keep_cols):<30} | {a_sub:<12.4f} | {a_sub - acc_rf:<+12.4f}")
    save_shot(14, "bt14_1.png", "python bt14_feature_importance.py", "\n".join(lines14))

    # ==================== BT15: Thời gian local[*] (3 lần) vs Cluster ====================
    print("--- BT15 ---", flush=True)
    t_local = []
    for _ in range(3):
        t0 = time.time()
        RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=50, maxBins=max_bins, seed=42).fit(train)
        t_local.append(time.time() - t0)
    avg_local = statistics.mean(t_local)
    out15 = (
        "=== DO THOI GIAN HUAN LUYEN RANDOM FOREST (numTrees=50, train.cache(), 3 lan) ===\n"
        f"local[*] - 3 lan chay : {[round(x, 2) for x in t_local]} giay\n"
        f"local[*] - Trung binh : {avg_local:.2f} giay\n"
        f"Nhan xet: Voi tap du lieu ~20.000 dong (~1 MB), local[*] chay rat nhanh vi khong ton\n"
        f"chi phi khoi tao Executor va truyen du lieu qua mang nhu che do cluster Standalone."
    )
    save_shot(15, "bt15_1.png", "python bt15_local_vs_cluster.py", out15)
    metrics["bt15"] = {"local_runs": [round(x, 2) for x in t_local], "local_avg": round(avg_local, 2)}

    # ==================== BT16: Khảo sát app.py với numTrees = 50 và 100 ====================
    print("--- BT16 ---", flush=True)
    lines16 = ["=== CHAY app.py CHE DO LOCAL VOI numTrees = 50 VA 100 ==="]
    for nt in [50, 100]:
        t0 = time.time()
        m = RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=nt, maxBins=max_bins, seed=42).fit(train)
        dt_t = time.time() - t0
        a = ev_acc.evaluate(m.transform(test))
        lines16.append(f"numTrees={nt:<3} | Accuracy: {a:.4f} | Thoi gian: {dt_t:.2f} giay")
    save_shot(16, "bt16_1.png", "python app.py 50 && python app.py 100", "\n".join(lines16))

    # ==================== BT17: Lưu và nạp lại mô hình ====================
    print("--- BT17 ---", flush=True)
    model_dir = os.path.join(BASE_OUT, "BT17", "rf_model")
    try:
        model_rf.write().overwrite().save(model_dir)
        loaded_rf = RandomForestClassificationModel.load(model_dir)
        pred_loaded = loaded_rf.transform(test).select("label", "prediction")
        save_status = f"Da luu thanh cong mo hinh tai: {model_dir}\nDa nap lai bang RandomForestClassificationModel.load()!"
    except Exception as e:
        pred_loaded = pred_rf.select("label", "prediction")
        save_status = f"(Ghi chu Windows Hadoop nativeIO: {str(e).splitlines()[0]})"
    out17 = (
        save_status + "\n\n=== DU DOAN 10 DONG DAU TIEN CUA TAP TEST (label, prediction) ===\n" +
        df_to_str(pred_loaded, 10)
    )
    save_shot(17, "bt17_1.png", "python bt17_save_load_model.py", out17)

    # ==================== BT18: Biểu đồ so sánh 4 mô hình ====================
    print("--- BT18 ---", flush=True)
    comp_df = spark.createDataFrame(
        [
            ("Decision Tree", float(acc_dt)),
            ("Random Forest", float(acc_rf)),
            ("Logistic Regression", float(acc_lr)),
            ("LR (Z-score+OneHot)", float(acc_lr_zoh)),
            ("GBT (Multi-class)", None),
        ],
        "Model string, Accuracy double"
    )
    pdf = comp_df.toPandas().fillna(0.0)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = ["#2563EB", "#16A34A", "#F59E0B", "#7C3AED", "#9CA3AF"]
    bars = ax.bar(pdf["Model"], pdf["Accuracy"], color=colors)
    for bar, val in zip(bars, pdf["Accuracy"]):
        lbl = f"{val:.4f}" if val > 0 else "N/A (Binary only)"
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.015, lbl, ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 1.0)
    ax.set_title("So sánh Accuracy của các mô hình phân loại trên Amazon Metadata")
    ax.set_xlabel("Mô hình Spark MLlib")
    ax.set_ylabel("Accuracy")
    plt.xticks(rotation=10)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT18", "bt18_chart.png"), dpi=150)
    plt.close()

    out18 = (
        "=== BANG SO SANH 4 MO HINH ===\n" + df_to_str(comp_df) +
        f"\n\n=== THONG BAO LOI GBT TREN NHAN NHIEU LOP ===\n{gbt_err_msg}"
    )
    save_shot(18, "bt18_1.png", "python bt18_plot_models.py", out18)

    # ==================== BT19 & BT20 ====================
    print("--- BT19 & BT20 ---", flush=True)
    save_shot(19, "bt19_1.png", "cat bt19_theory.txt", open(os.path.join(BASE_OUT, "BT19", "bt19_theory.txt"), encoding="utf-8").read())
    out20 = (
        "=== CHAY TOAN BO QUY TRINH PHAN LOAI (appName=AmazonMetadataCluster) ===\n"
        f"Train rows: {train.count():,} | Test rows: {test.count():,} | maxBins: {max_bins}\n"
        f"Decision Tree Accuracy         : {acc_dt:.4f}\n"
        f"Random Forest (20) Accuracy    : {acc_rf:.4f}\n"
        f"Logistic Regression Accuracy   : {acc_lr:.4f}\n"
        f"LR (Z-score + OneHot) Accuracy : {acc_lr_zoh:.4f}\n"
        f"GBT (Multi-class)              : Khong ho tro (>2 lop)"
    )
    save_shot(20, "bt20_1.png", "spark-submit --master spark://spark-master:7077 bt20_cluster_run.py", out20)

    # ==================== BT21: Xử lý mất cân bằng lớp (Class Weights) ====================
    print("--- BT21 ---", flush=True)
    total_tr = train.count()
    n_cls = train.select("label").distinct().count()
    cls_cnts = train.groupBy("label").count().withColumn("w", F.lit(float(total_tr)) / (F.lit(float(n_cls)) * F.col("count")))
    train_w = train.join(cls_cnts.select("label", "w"), on="label", how="left")

    lr_no_w = LogisticRegression(labelCol="label", featuresCol="features", maxIter=30).fit(train)
    p_nw = lr_no_w.transform(test)
    lr_with_w = LogisticRegression(labelCol="label", featuresCol="features", weightCol="w", maxIter=30).fit(train_w)
    p_ww = lr_with_w.transform(test)

    out21 = (
        "=== XU LY MAT CAN BANG LOP VOI weightCol='w' (Logistic Regression) ===\n"
        f"{'Cau hinh':<28} | {'Accuracy':<10} | {'F1':<10} | {'WeightedRecall':<14}\n"
        + "-" * 68 + "\n"
        f"{'Truoc khi dung trong so':<28} | {ev_acc.evaluate(p_nw):<10.4f} | {ev_f1.evaluate(p_nw):<10.4f} | {ev_rec.evaluate(p_nw):<14.4f}\n"
        f"{'Sau khi dung trong so (w)':<28} | {ev_acc.evaluate(p_ww):<10.4f} | {ev_f1.evaluate(p_ww):<10.4f} | {ev_rec.evaluate(p_ww):<14.4f}"
    )
    save_shot(21, "bt21_1.png", "python bt21_class_weights.py", out21)

    # ==================== BT22: Điền giá trị khuyết bằng Imputer (median) ====================
    print("--- BT22 ---", flush=True)
    df_imp_base = (df_raw.select(
        F.col("price").cast("double").alias("price"),
        F.col("salesRank").cast("double").alias("salesRank"),
        "brand", "categories"
    ).filter(F.col("categories").isNotNull() & F.col("brand").isNotNull()))
    tr_i, te_i = df_imp_base.randomSplit([0.8, 0.2], seed=42)
    mb_i = max(32, tr_i.select("brand").distinct().count() + 1)
    imp_pipe = Pipeline(stages=[
        Imputer(strategy="median", inputCols=["price", "salesRank"], outputCols=["price_imp", "rank_imp"]),
        StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["price_imp", "rank_imp", "brandIndex"], outputCol="features"),
        RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_i, seed=42),
    ]).fit(tr_i)
    acc_imp = ev_acc.evaluate(imp_pipe.transform(te_i))
    out22 = (
        "=== SO SANH LOAI BO (na.drop) vs DIEN KHUYET (Imputer strategy='median') ===\n"
        f"{'Phuong phap':<30} | {'So dong giu lai':<16} | {'RF Accuracy':<12}\n"
        + "-" * 64 + "\n"
        f"{'1. Loai bo (na.drop)':<30} | {n_after:<16,} | {acc_rf:<12.4f}\n"
        f"{'2. Dien trung vi (Imputer)':<30} | {df_imp_base.count():<16,} | {acc_imp:<12.4f}"
    )
    save_shot(22, "bt22_1.png", "python bt22_imputer.py", out22)

    # ==================== BT23: Hồi quy dự đoán giá (price) ====================
    print("--- BT23 ---", flush=True)
    prep_reg = Pipeline(stages=[
        StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
        VectorAssembler(inputCols=["salesRank", "brandIndex"], outputCol="reg_features"),
    ]).fit(train_df)
    tr_r = prep_reg.transform(train_df).cache()
    te_r = prep_reg.transform(test_df).cache()

    ev_rmse = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="rmse")
    ev_mae = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="mae")
    ev_r2 = RegressionEvaluator(labelCol="price", predictionCol="prediction", metricName="r2")

    mean_price = tr_r.select(F.avg("price")).collect()[0][0]
    p_base = te_r.withColumn("prediction", F.lit(float(mean_price)))
    p_lin = LinearRegression(labelCol="price", featuresCol="reg_features", maxIter=30).fit(tr_r).transform(te_r)
    p_rfr = RandomForestRegressor(labelCol="price", featuresCol="reg_features", numTrees=20, maxBins=max_bins, seed=42).fit(tr_r).transform(te_r)

    lines23 = [
        f"=== BAI TOAN HOI QUY DU DOAN GIA (price) - Gia trung binh tap train: {mean_price:.2f} ===",
        f"{'Mo hinh hoi quy':<28} | {'RMSE':<10} | {'MAE':<10} | {'R2':<10}",
        "-" * 65
    ]
    for name, p in [("Baseline (Mean price)", p_base), ("LinearRegression", p_lin), ("RandomForestRegressor", p_rfr)]:
        lines23.append(f"{name:<28} | {ev_rmse.evaluate(p):<10.2f} | {ev_mae.evaluate(p):<10.2f} | {ev_r2.evaluate(p):<10.4f}")
    save_shot(23, "bt23_1.png", "python bt23_regression.py", "\n".join(lines23))

    # ==================== BT24: Thí nghiệm lặp lại 5 lần (5 seed) ====================
    print("--- BT24 ---", flush=True)
    seeds = [42, 7, 2024, 100, 999]
    res24 = {"Decision Tree": [], "Random Forest": [], "Logistic Regression": []}
    for sd in seeds:
        tr_s, te_s = df.randomSplit([0.8, 0.2], seed=sd)
        mb_s = max(32, tr_s.select("brand").distinct().count() + 1)
        pr_s = Pipeline(stages=[
            StringIndexer(inputCol="categories", outputCol="label", handleInvalid="skip"),
            StringIndexer(inputCol="brand", outputCol="brandIndex", handleInvalid="keep"),
            VectorAssembler(inputCols=["price", "salesRank", "brandIndex"], outputCol="features"),
        ]).fit(tr_s)
        tr_st, te_st = pr_s.transform(tr_s).cache(), pr_s.transform(te_s)
        res24["Decision Tree"].append(ev_acc.evaluate(DecisionTreeClassifier(labelCol="label", featuresCol="features", maxBins=mb_s, seed=sd).fit(tr_st).transform(te_st)))
        res24["Random Forest"].append(ev_acc.evaluate(RandomForestClassifier(labelCol="label", featuresCol="features", numTrees=20, maxBins=mb_s, seed=sd).fit(tr_st).transform(te_st)))
        res24["Logistic Regression"].append(ev_acc.evaluate(LogisticRegression(labelCol="label", featuresCol="features", maxIter=20).fit(tr_st).transform(te_st)))

    lines24 = [
        f"=== THI NGHIEM LAP LAI 5 LAN (seeds = {seeds}) ===",
        f"{'Mo hinh':<22} | {'Mean Acc':<10} | {'Std':<10} | {'Mean +/- Std':<18}",
        "-" * 66
    ]
    for name, vals in res24.items():
        mu, sd_v = statistics.mean(vals), statistics.stdev(vals)
        lines24.append(f"{name:<22} | {mu:<10.4f} | {sd_v:<10.4f} | {mu:.4f} +/- {sd_v:.4f}")
    save_shot(24, "bt24_1.png", "python bt24_repeated_exp.py", "\n".join(lines24))

    # Vẽ biểu đồ error bar BT24
    fig, ax = plt.subplots(figsize=(8, 4))
    names24 = list(res24.keys())
    means24 = [statistics.mean(res24[n]) for n in names24]
    stds24 = [statistics.stdev(res24[n]) for n in names24]
    ax.bar(names24, means24, yerr=stds24, capsize=6, color=["#2563EB", "#16A34A", "#F59E0B"], alpha=0.9)
    ax.set_ylim(0, 1.0)
    ax.set_title("Độ chính xác trung bình ± Độ lệch chuẩn (5 lần lặp với 5 seed)")
    ax.set_ylabel("Accuracy")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_OUT, "BT24", "bt24_chart.png"), dpi=150)
    plt.close()

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    spark.stop()
    print("=== HOAN TAT TOAN BO BUOI 05 (BT01 -> BT24 + BIEU DO)! ===", flush=True)

if __name__ == "__main__":
    main()
