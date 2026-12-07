# Databricks notebook source
# How well the index answers the logged questions: the share of questions whose expected article is in the
# first five results.

# COMMAND ----------

# MAGIC %pip install databricks-ai-search==0.84 mlflow==2.9.2

# COMMAND ----------

import time
from concurrent.futures import ThreadPoolExecutor

import mlflow
from databricks.ai_search.client import AISearchClient


def search_with_retry(query_text, attempts=3, timeout_s=60):
    # Bounded retry with exponential backoff and a per-call timeout; re-raises after the last attempt.
    for attempt in range(attempts):
        pool = ThreadPoolExecutor(max_workers=1)
        try:
            return pool.submit(index.similarity_search, query_text=query_text, columns=["path"],
                               num_results=5).result(timeout=timeout_s)
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)
        finally:
            pool.shutdown(wait=False)

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

vector_search_endpoint_name = "help_center_search"
vs_index_name = f"{CATALOG}.{SCHEMA}.docs_index"

index = AISearchClient(disable_notice=True).get_index(endpoint_name=vector_search_endpoint_name,
                                                         index_name=vs_index_name)
questions = spark.table(f"{CATALOG}.{SCHEMA}.qa_log").collect()
skipped = sum(1 for q in questions if q.expected_article is None)
questions = [q for q in questions if q.expected_article is not None]
print(f"Skipped {skipped} question(s) with no expected_article")

if not questions:
    raise ValueError("qa_log has no questions to evaluate; refusing to log a hit rate")

hits = 0
for q in questions:
    found = search_with_retry(q.question)
    paths = [row[0] for row in found["result"]["data_array"]]
    hits += any(p == q.expected_article for p in paths)

with mlflow.start_run(run_name="help_center_retrieval"):
    mlflow.log_metric("hit_rate_at_5", hits / max(len(questions), 1))
