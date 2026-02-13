import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, regexp_extract, length, avg, desc, trim

# 1. Initialize Spark
spark = SparkSession.builder.appName("Book Metadata Analysis").getOrCreate()

# 2. Load Data (Update path if needed)
input_path = "D184MB/*.txt" 
books_df = spark.sparkContext.wholeTextFiles(input_path).toDF(["full_path", "text"])

# ---------------------------------------------------------
# STEP 1: EXTRACT METADATA
# ---------------------------------------------------------
print("Extracting metadata from books...")

books_with_meta = books_df.select(
    trim(regexp_extract(col("text"), r"Title:\s+([^\r\n]+)", 1)).alias("title"),
    trim(regexp_extract(col("text"), r"Release Date:\s+([^\r\n]+)", 1)).alias("release_date"),
    trim(regexp_extract(col("text"), r"Language:\s+([^\r\n]+)", 1)).alias("language"),
    trim(regexp_extract(col("text"), r"Character set encoding:\s+([^\r\n]+)", 1)).alias("encoding")
)

# Add Release Year column
books_final = books_with_meta.withColumn(
    "release_year", 
    regexp_extract(col("release_date"), r"(\d{4})", 1)
)

# ---------------------------------------------------------
# STEP 2: SAVE AS "metadata.csv"
# ---------------------------------------------------------
# We convert to Pandas to save a SINGLE, standard CSV file.
# This makes it easy to open in Excel or download.

output_filename = "metadata.csv"
print(f"Saving data to {output_filename}...")

# Convert to Pandas DataFrame and save locally
pdf = books_final.toPandas()
pdf.to_csv(output_filename, index=False)

print(f"Success! File saved as: {output_filename}")

# ---------------------------------------------------------
# STEP 3: PERFORM REQUIRED ANALYSIS
# ---------------------------------------------------------
print("\n" + "="*40)
print("ANALYSIS REPORT")
print("="*40)

# 1. Books Released Each Year
print("\n[1] Books Released Each Year:")
books_final.filter(col("release_year") != "") \
    .groupBy("release_year") \
    .count() \
    .orderBy("release_year") \
    .show(100)

# 2. Most Common Language
print("\n[2] Most Common Language:")
books_final.groupBy("language") \
    .count() \
    .orderBy(desc("count")) \
    .show(1)

# 3. Average Title Length
print("\n[3] Average Title Length (Characters):")
books_final.select(avg(length(col("title"))).alias("avg_title_length")).show()

spark.stop()