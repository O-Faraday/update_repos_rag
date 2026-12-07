# Databricks notebook source
# The help-center assistant: the closest chunks of the index, then an answer by a chat model. Run by hand to
# try questions; the answers are kept in the questions log.

# COMMAND ----------

# MAGIC %pip install langchain==0.1.20 langchain-community==0.0.38 databricks-ai-search==0.84

# COMMAND ----------

import hashlib
from datetime import datetime, timezone

import time

from databricks.ai_search.client import AISearchClient
from langchain_community.chat_models import ChatDatabricks
from langchain_community.vectorstores import DatabricksVectorSearch

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
USER_EMAIL = dbutils.widgets.get("user_email")
QUESTION = dbutils.widgets.get("question")

vector_search_endpoint_name = "help_center_search"
vs_index_name = f"{CATALOG}.{SCHEMA}.docs_index"
chat_endpoint = "databricks-meta-llama-3-70b-instruct"


def _with_retry(call, attempts=3, backoff_s=2):
    # Bounded retry with backoff for transient failures of the search and model services.
    for attempt in range(attempts):
        try:
            return call()
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(backoff_s * 2 ** attempt)

index = AISearchClient(disable_notice=True).get_index(endpoint_name=vector_search_endpoint_name,
                                                         index_name=vs_index_name)
store = DatabricksVectorSearch(index, text_column="chunk")
context = "\n\n".join(d.page_content for d in _with_retry(lambda: store.similarity_search(QUESTION, k=5)))

llm = ChatDatabricks(endpoint=chat_endpoint, max_tokens=500)
answer = _with_retry(lambda: llm.invoke(f"Answer from these articles only.\n\n{context}\n\nQuestion: {QUESTION}")).content
print(answer)

spark.createDataFrame(
    # Pseudonymous user ID: SHA-256 of the normalised email, never the email itself.
    [(hashlib.sha256(USER_EMAIL.strip().lower().encode()).hexdigest(), QUESTION, answer, datetime.now(timezone.utc).isoformat())],
    "user_email string, question string, answer string, asked_at string",
).write.mode("append").option("mergeSchema", "true").saveAsTable(f"{CATALOG}.{SCHEMA}.qa_log")
