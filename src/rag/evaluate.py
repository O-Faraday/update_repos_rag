# Databricks notebook source
# How well the index answers the logged questions: the share of questions whose expected article is in the
# first five results.

# COMMAND ----------

# MAGIC %pip install databricks-vectorsearch==0.40 mlflow==2.9.2

# COMMAND ----------

import mlflow
from databricks.vector_search.client import VectorSearchClient

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

vector_search_endpoint_name = "help_center_search"
vs_index_name = f"{CATALOG}.{SCHEMA}.docs_index"

index = VectorSearchClient(disable_notice=True).get_index(endpoint_name=vector_search_endpoint_name,
                                                         index_name=vs_index_name)
questions = spark.table(f"{CATALOG}.{SCHEMA}.qa_log").collect()

hits = 0
for q in questions:
    found = index.similarity_search(query_text=q.question, columns=["path"], num_results=5)
    paths = [row[0] for row in found["result"]["data_array"]]
    hits += any(q.expected_article in p for p in paths)

with mlflow.start_run(run_name="help_center_retrieval"):
    mlflow.log_metric("hit_rate_at_5", hits / max(len(questions), 1))
