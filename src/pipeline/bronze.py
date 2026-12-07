# The raw help-center articles, one row per Markdown file of the volume, and their latest version.
import dlt
from pyspark.sql import functions as F

DOCS_PATH = spark.conf.get("docs_path")


@dlt.table(comment="Raw help-center articles, one row per file.")
@dlt.expect_or_drop("path_not_null", "path IS NOT NULL")
@dlt.expect_or_drop("modified_at_not_null", "modified_at IS NOT NULL")
@dlt.expect("body_not_empty", "body IS NOT NULL AND length(body) > 0")
def bronze_docs():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "text")
        .option("cloudFiles.allowOverwrites", "true")  # re-read articles rewritten at the same path
        .option("wholetext", "true")
        .load(DOCS_PATH)
        .select(
            F.col("_metadata.file_path").alias("path"),
            F.col("_metadata.file_modification_time").alias("modified_at"),
            F.col("value").alias("body"),
        )
    )


dlt.create_streaming_table("docs_current", comment="The latest version of each article.")

dlt.apply_changes(
    target="docs_current",
    source="bronze_docs",
    keys=["path"],
    sequence_by="modified_at",
    stored_as_scd_type=1,
)
