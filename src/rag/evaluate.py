# Databricks notebook source
# How well the index answers the logged questions: the share of questions whose expected article is in the
# first five results.

# COMMAND ----------

# MAGIC %pip install databricks-ai-search==0.84 mlflow==2.9.2

# COMMAND ----------

import time

import mlflow
from databricks.ai_search.client import AISearchClient

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

vector_search_endpoint_name = "help_center_search"
vs_index_name = f"{CATALOG}.{SCHEMA}.docs_index"

index = AISearchClient(disable_notice=True).get_index(endpoint_name=vector_search_endpoint_name,
                                                         index_name=vs_index_name)
# Rows without an expected article cannot be scored; they are left out of the hit rate.
questions = spark.table(f"{CATALOG}.{SCHEMA}.qa_log").where("expected_article IS NOT NULL").collect()
if not questions:
    raise ValueError("qa_log has no questions with an expected_article; nothing to evaluate")


def _search(text, attempts=3):
    for attempt in range(attempts):
        try:
            return index.similarity_search(query_text=text, columns=["path"], num_results=5)
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)

hits = 0
for q in questions:
    found = _search(q.question)
    paths = [row[0] for row in found["result"]["data_array"]]
    hits += any(p == q.expected_article for p in paths)

with mlflow.start_run(run_name="help_center_retrieval"):
    mlflow.log_metric("hit_rate_at_5", hits / len(questions))
