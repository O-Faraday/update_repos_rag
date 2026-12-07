# The chunks fit to be indexed: not empty, not too long.
from pyspark import pipelines as dp
from pyspark.sql import functions as F


@dp.materialized_view(comment="Chunks fit to be indexed: a body of 20 to 2,000 characters.")
@dp.expect_or_drop("has_id", "chunk_id IS NOT NULL")
@dp.expect_or_drop("readable_length", "length(chunk) BETWEEN 20 AND 2000")
def indexable_chunks():
    return spark.read.table("silver_chunks").select("chunk_id", "path", "chunk", F.col("modified_at"))


# Keeps the rows dropped above (no id, empty, too short or too long) so oversized chunks can be re-split.
@dp.materialized_view(comment="Chunks rejected from indexable_chunks: missing id or a body outside 20 to 2,000 characters.")
def indexable_chunks_quarantine():
    return (
        spark.read.table("silver_chunks")
        .where("chunk_id IS NULL OR chunk IS NULL OR length(chunk) NOT BETWEEN 20 AND 2000")
        .select("chunk_id", "path", "chunk", F.col("modified_at"))
    )
