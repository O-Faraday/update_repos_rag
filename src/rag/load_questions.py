# Databricks notebook source
# The questions customers asked the help center, kept to evaluate the answers.

# COMMAND ----------

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

questions = (
    spark.read.format("csv")
    .option("header", "true")
    .option("inferSchema", "true")
    .load(f"/Volumes/{CATALOG}/{SCHEMA}/raw/questions")
)
questions.write.mode("append").saveAsTable(f"{CATALOG}.{SCHEMA}.qa_log")
