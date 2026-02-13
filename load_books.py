from pyspark.sql import SparkSession
from pyspark.sql.functions import col, element_at, split

# 1. Initialize Spark
spark = SparkSession.builder \
    .appName("Gutenberg Loader") \
    .getOrCreate()

# 2. Define the path to your data
# We assume the text files are inside the "D184MB" folder shown in your screenshot
# The "/*.txt" part tells Spark to read all text files in that folder
input_path = "D184MB/*.txt"

# 3. Read the files
# wholeTextFiles reads files as (filename, content) pairs
rdd = spark.sparkContext.wholeTextFiles(input_path)

# 4. Convert to DataFrame with initial columns
raw_df = rdd.toDF(["full_path", "text"])

# 5. Clean up to match your assignment schema
# We split the full path by "/" and take the last part (-1) to get just "10.txt"
books_df = raw_df.withColumn("file_name", element_at(split(col("full_path"), "/"), -1)) \
                 .select("file_name", "text")

# 6. Verify the result
print("\n--- Schema ---")
books_df.printSchema()

print("\n--- First 5 Books ---")
books_df.select("file_name").show(5)

print("\n--- Row Count ---")
print(f"Total books loaded: {books_df.count()}")

# Stop the session
spark.stop()