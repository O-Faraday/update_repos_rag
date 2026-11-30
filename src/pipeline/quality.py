# The chunks fit to be indexed: not empty, not too long.
from pyspark import pipelines as dp
from pyspark.sql import functions as F


@dp.materialized_view(comment="Chunks fit to be indexed: a body of 20 to 2,000 characters.")
@dp.expect_or_drop("has_id", "chunk_id IS NOT NULL")
@dp.expect_or_drop("readable_length", "length(chunk) BETWEEN 20 AND 2000")
def indexable_chunks():
    return spark.read.table("silver_chunks").select("chunk_id", "path", "chunk", F.col("modified_at"))
