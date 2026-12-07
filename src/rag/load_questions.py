# Databricks notebook source
# The questions customers asked the help center, kept to evaluate the answers.

# COMMAND ----------

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

questions = (
    spark.read.format("csv")
    .option("header", "true")
    .schema("user_email STRING, question STRING, expected_article STRING, asked_at TIMESTAMP")
    .load(f"/Volumes/{CATALOG}/{SCHEMA}/raw/questions")
)
target = f"{CATALOG}.{SCHEMA}.qa_log"
if not spark.catalog.tableExists(target):
    questions.write.mode("append").saveAsTable(target)
else:
    # MERGE on (user_email, asked_at) so rereading the folder does not duplicate rows; no overwrite, chain.py also writes here
    questions.dropDuplicates().createOrReplaceTempView("new_questions")
    spark.sql(f"""
        MERGE INTO {target} AS t
        USING new_questions AS s
        ON t.user_email = s.user_email AND t.asked_at = s.asked_at
        WHEN MATCHED THEN UPDATE SET t.question = s.question, t.expected_article = s.expected_article
        WHEN NOT MATCHED THEN INSERT (user_email, question, expected_article, asked_at)
          VALUES (s.user_email, s.question, s.expected_article, s.asked_at)
    """)
