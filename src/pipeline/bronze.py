# The raw help-center articles, one row per Markdown file of the volume, and their latest version.
import dlt
from pyspark import pipelines as dp
from pyspark.sql import functions as F

DOCS_PATH = spark.conf.get("docs_path")


@dp.table(comment="Raw help-center articles, one row per file.")
def bronze_docs():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "text")
        .option("wholetext", "true")
        .load(DOCS_PATH)
        .select(
            F.col("_metadata.file_path").alias("path"),
            F.col("_metadata.file_modification_time").alias("modified_at"),
            F.col("value").alias("body"),
        )
    )


dlt.create_streaming_table("docs_current", comment="The latest version of each article.")

dp.create_auto_cdc_flow(
    target="docs_current",
    source="bronze_docs",
    keys=["path"],
    sequence_by="modified_at",
    stored_as_scd_type=1,
)
