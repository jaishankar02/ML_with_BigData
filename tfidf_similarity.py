from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, regexp_replace, udf
from pyspark.ml.feature import Tokenizer, StopWordsRemover, HashingTF, IDF, Normalizer
from pyspark.ml.linalg import Vectors
from pyspark.sql.types import DoubleType
import os

# ---------------------------
# 1. Start Spark
# ---------------------------
spark = SparkSession.builder \
    .appName("TFIDF Book Similarity") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# ---------------------------
# 2. Load only 50 books
# ---------------------------
BOOK_DIR = "D184MB"

files = sorted(os.listdir(BOOK_DIR))[:100]
data = []

for f in files:
    with open(os.path.join(BOOK_DIR, f), "r", encoding="utf-8", errors="ignore") as file:
        data.append((f, file.read()))

df = spark.createDataFrame(data, ["file_name", "text"])

# ---------------------------
# 3. Preprocessing
# ---------------------------
df = df.withColumn(
    "clean_text",
    regexp_replace("text", r"\*\*\* START OF.*?\*\*\*", "")
)

df = df.withColumn(
    "clean_text",
    regexp_replace("clean_text", r"\*\*\* END OF.*?\*\*\*", "")
)

df = df.withColumn(
    "clean_text",
    lower(regexp_replace("clean_text", "[^a-zA-Z\\s]", ""))
)

# Tokenize
tokenizer = Tokenizer(inputCol="clean_text", outputCol="words")
df = tokenizer.transform(df)

# Remove stopwords
remover = StopWordsRemover(inputCol="words", outputCol="filtered_words")
df = remover.transform(df)

# ---------------------------
# 4. TF-IDF
# ---------------------------
tf = HashingTF(
    inputCol="filtered_words",
    outputCol="rawFeatures",
    numFeatures=20000
)
df = tf.transform(df)

idf = IDF(inputCol="rawFeatures", outputCol="features")
idf_model = idf.fit(df)
df = idf_model.transform(df)

# Normalize vectors
normalizer = Normalizer(inputCol="features", outputCol="normFeatures")
df = normalizer.transform(df)

# ---------------------------
# 5. Cosine Similarity
# ---------------------------
def cosine_sim(v1, v2):
    return float(v1.dot(v2))

cosine_udf = udf(cosine_sim, DoubleType())

df1 = df.select(
    col("file_name").alias("file1"),
    col("normFeatures").alias("vec1")
)

df2 = df.select(
    col("file_name").alias("file2"),
    col("normFeatures").alias("vec2")
)

similarity_df = df1.crossJoin(df2) \
    .filter(col("file1") != col("file2")) \
    .withColumn("cosine_similarity", cosine_udf(col("vec1"), col("vec2")))

# ---------------------------
# 6. TOP-5 SIMILAR BOOKS TO 10.txt
# ---------------------------
print("\nTOP 5 books similar to 10.txt:\n")

top5 = similarity_df \
    .filter(col("file1") == "10.txt") \
    .orderBy(col("cosine_similarity").desc()) \
    .select("file2", "cosine_similarity") \
    .limit(5)

top5.show(truncate=False)

spark.stop()
