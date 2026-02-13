# CSL7110 Big Data Assignment 1 - Project Documentation

This repository contains the implementation and analysis for the Big Data Assignment 1. The project involves running MapReduce jobs using Hadoop and advanced data analysis using PySpark.

## Project Structure

```text
.
├── author_influence.py    # PySpark: Constructs author influence network
├── book_analysis.py      # PySpark: Metadata extraction and analysis
├── load_books.py         # PySpark: Utility to load Gutenberg files into DataFrame
├── tfidf_similarity.py    # PySpark: TF-IDF based book similarity calculation
├── book_similarity_50/    # Generated: CSV output of similarity calculation
├── WordCount.java         # Hadoop: MapReduce WordCount implementation
├── D184MB/                # Dataset: eBook text files (Project Gutenberg)
├── Images/                # Screenshots and figures for the report
├── q2/                    # Supplementary files for Question 2
├── metadata.csv           # Generated: Extracted book metadata
├── bonus_pagerank_viz.py  # Bonus: PageRank analysis and visualization
├── bonus_network_viz.png  # Generated: Author influence network graph
├── output_alpha.txt       # Generated: Final merged WordCount output
└── analysis_report.txt    # Generated: Results from metadata analysis
```

## Prerequisites

- **Hadoop**: Single Node Cluster installed and configured.
- **Spark**: Apache Spark (tested with version 3.5.5).
- **Python Libraries**:
  - `pyspark`
  - `pandas`
  - `numpy`

## Execution Instructions

### 1. Hadoop WordCount

To run the WordCount job, follow these steps:

#### A. Compilation
Compile the Java source using the Hadoop classpath:
```bash
hadoop com.sun.tools.javac.Main WordCount.java
jar cf WordCount.jar WordCount*.class
```

#### B. Setup HDFS
Ensure the input files are in HDFS (using `200.txt` as an example):
```bash
hadoop fs -mkdir -p /user/input
hadoop fs -copyFromLocal 200.txt /user/input
```

#### C. Run the Job
Execute the MapReduce job:
```bash
hadoop jar WordCount.jar WordCount /user/input /user/output
```

#### D. Retrieve Results
Merge and download the output parts:
```bash
hadoop fs -getmerge /user/output output_alpha.txt
head output_alpha.txt
```

---

### 2. PySpark Analysis

The Spark scripts should be executed using `spark-submit`.

#### A. Book Metadata Analysis
This script extracts titles, release dates, languages, and encodings from the Gutenberg files. It calculates release trends and average title lengths.
```bash
spark-submit book_analysis.py
```
*   **Output**: Generates `metadata.csv` and prints a summary report to the console.

#### B. Author Influence Network
This script builds a directed graph of authors where an edge represents an influence potential (Author A published within 5 years before Author B).
```bash
spark-submit author_influence.py
```
*   **Output**: Displays the Top 5 most influential (Highest Out-Degree) and most influenced (Highest In-Degree) authors.

#### C. Book Similarity (TF-IDF)
This script calculates the cosine similarity between book vectors based on their TF-IDF scores. It processes a subset of the dataset (e.g., first 100 books) to optimize performance.
```bash
spark-submit tfidf_similarity.py
```
*   **Output**: Identifies and displays the books most similar to the target file `10.txt`. The full pairwise similarity results are saved in the `book_similarity_50/` folder as a CSV.

---

### 3. Bonus: Network Visualization & PageRank

This section covers the advanced analysis of the author influence network.

#### A. Influence Visualization (PageRank)
This script calculates the **PageRank** of authors based on the temporal influence graph and generates a high-quality visualization of the top influencers.
```bash
python3 bonus_pagerank_viz.py
```
*   **Output**: 
    - Prints the **Top 5 Authors by PageRank** to the console.
    - Generates `bonus_network_viz.png`, a circular network graph displaying the relationships between the most influential authors (node size corresponds to PageRank).

## Results Summary

- **WordCount**: Successfully filtered punctuation and aggregated counts for large text files.
- **Metadata**: Processed ~425 files, identifying English as the most common language.
- **Influence**: Identified key literary figures like Charles Dickens and Edgar Rice Burroughs as central nodes in the influence network.
- **Similarity**: Quantified conceptual overlap between the King James Bible (`10.txt`) and other theological or historical texts in the dataset.
