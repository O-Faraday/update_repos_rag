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
from langchain_community.embeddings import DatabricksEmbeddings
from langchain_community.vectorstores import DatabricksVectorSearch

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
USER_EMAIL = dbutils.widgets.get("user_email")
QUESTION = dbutils.widgets.get("question")

vector_search_endpoint_name = "help_center_search"
vs_index_name = f"{CATALOG}.{SCHEMA}.docs_index"
chat_endpoint = "databricks-meta-llama-3-70b-instruct"


def _with_retry(call, attempts=3, backoff_s=2):
    # bounded retry with exponential backoff for transient failures of the remote services
    for attempt in range(attempts):
        try:
            return call()
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(backoff_s * 2 ** attempt)

index = AISearchClient(disable_notice=True).get_index(endpoint_name=vector_search_endpoint_name,
                                                         index_name=vs_index_name)
# must be the same embedding endpoint build_index uses to embed the documents of this Direct Access index
store = DatabricksVectorSearch(index, text_column="chunk",
                               embedding=DatabricksEmbeddings(endpoint="databricks-bge-large-en"))
context = "\n\n".join(d.page_content for d in _with_retry(lambda: store.similarity_search(QUESTION, k=5)))

llm = ChatDatabricks(endpoint=chat_endpoint, max_tokens=500)
answer = _with_retry(lambda: llm.invoke(f"Answer from these articles only.\n\n{context}\n\nQuestion: {QUESTION}")).content
print(answer)

# append on purpose: every run is its own log entry, so a rerun adds a new row by design (no MERGE key)
spark.createDataFrame(
    # user_email keeps its name for existing readers but now holds a SHA-256 of the normalised email, not the address
    [(hashlib.sha256(USER_EMAIL.strip().lower().encode("utf-8")).hexdigest(), QUESTION, answer, datetime.now(timezone.utc).isoformat())],
    "user_email string, question string, answer string, asked_at string",
).write.mode("append").option("mergeSchema", "true").saveAsTable(f"{CATALOG}.{SCHEMA}.qa_log")
