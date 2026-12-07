# Databricks notebook source
# The search index of the help center: each chunk embedded and written to the index.

# COMMAND ----------

# MAGIC %pip install databricks-ai-search==0.84 requests==2.34.2

# COMMAND ----------

import time

import requests
from databricks.ai_search.client import AISearchClient

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

vector_search_endpoint_name = "help_center_search"
vs_index_name = f"{CATALOG}.{SCHEMA}.docs_index"
embedding_endpoint = "databricks-bge-large-en"

# The workspace host and the secret of the embedding calls.
HOST = "https://help-center.cloud.databricks.example"
api_secret = dbutils.secrets.get(scope="<secret scope>", key="api_secret")

# COMMAND ----------


def embed(text, attempts=3):
    # Bounded retry with exponential backoff; the last failure is raised to fail the run clearly.
    for attempt in range(attempts):
        try:
            response = requests.post(
                f"{HOST}/serving-endpoints/{embedding_endpoint}/invocations",
                headers={"Authorization": f"Bearer {api_secret}"},
                json={"input": [text]},
            timeout=30)
            response.raise_for_status()
            return response.json()["data"][0]["embedding"]
        except requests.RequestException:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)


# COMMAND ----------

client = AISearchClient(disable_notice=True)
try:
    index = client.get_index(endpoint_name=vector_search_endpoint_name, index_name=vs_index_name)
except Exception:
    index = client.create_direct_access_index(
        endpoint_name=vector_search_endpoint_name,
        index_name=vs_index_name,
        primary_key="chunk_id",
        embedding_dimension=1024,
        embedding_vector_column="embedding",
        schema={"chunk_id": "string", "path": "string", "chunk": "string", "embedding": "array<float>"},
    )

# Every chunk again, every run.
chunks = spark.table(f"{CATALOG}.{SCHEMA}.indexable_chunks").toPandas()
rows = [{"chunk_id": r.chunk_id, "path": r.path, "chunk": r.chunk, "embedding": embed(r.chunk)}
        for r in chunks.itertuples()]
index.upsert(rows)
print(f"{len(rows)} chunks written to {vs_index_name}")
