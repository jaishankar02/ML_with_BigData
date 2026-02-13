from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, input_file_name, regexp_extract, max
)

# ------------------------------------
# 1. Spark Session
# ------------------------------------
spark = SparkSession.builder \
    .appName("Author Influence Network") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# ------------------------------------
# 2. Load ALL lines from all books
# ------------------------------------
BOOK_DIR = "D184MB/*.txt"

lines = spark.read.text(BOOK_DIR) \
    .withColumn("file", input_file_name())

# ------------------------------------
# 3. Extract Author Lines
# ------------------------------------
authors = lines.filter(col("value").rlike("^Author:")) \
    .select(
        col("file"),
        regexp_extract("value", r"Author:\s*(.*)", 1).alias("author")
    )

# ------------------------------------
# 4. Extract Year Lines (Release or Posting)
# ------------------------------------
years = lines.filter(col("value").rlike("Release Date|Posting Date")) \
    .select(
        col("file"),
        regexp_extract("value", r"(18|19|20)\d{2}", 0).alias("year")
    )

# ------------------------------------
# 5. Combine Author + Year PER FILE
# ------------------------------------
books = authors.join(years, on="file") \
    .filter(col("author") != "") \
    .filter(col("year") != "") \
    .withColumn("year", col("year").cast("int")) \
    .select("author", "year") \
    .distinct()

print("\nTotal usable books:", books.count())
books.show(5, truncate=False)

# ------------------------------------
# 6. Influence Window
# ------------------------------------
X = 5

b1 = books.alias("b1")
b2 = books.alias("b2")

edges = b1.join(
    b2,
    (col("b1.author") != col("b2.author")) &
    (col("b1.year") < col("b2.year")) &
    ((col("b2.year") - col("b1.year")) <= X)
).select(
    col("b1.author").alias("author1"),
    col("b2.author").alias("author2")
).distinct()

print("\nTotal influence edges:", edges.count())
edges.show(10, truncate=False)

# ------------------------------------
# 7. OUT-DEGREE
# ------------------------------------
out_degree = edges.groupBy("author1") \
    .count() \
    .withColumnRenamed("count", "out_degree") \
    .orderBy(col("out_degree").desc())

print("\nTop 5 Authors by OUT-DEGREE\n")
out_degree.show(5, truncate=False)

# ------------------------------------
# 8. IN-DEGREE
# ------------------------------------
in_degree = edges.groupBy("author2") \
    .count() \
    .withColumnRenamed("count", "in_degree") \
    .orderBy(col("in_degree").desc())

print("\nTop 5 Authors by IN-DEGREE\n")
in_degree.show(5, truncate=False)

spark.stop()
