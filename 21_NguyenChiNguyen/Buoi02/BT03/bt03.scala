// Bài tập 3: Phân biệt Transformation và Action (chạy trong spark-shell)
val rdd1 = spark.sparkContext.parallelize(1 to 100)
val rdd2 = rdd1.map(_ * 3)
val rdd3 = rdd2.filter(_ % 2 == 0)

println("Số phần tử chia hết cho 2: " + rdd3.count())
println("=== LINEAGE (toDebugString) ===")
println(rdd3.toDebugString)
