# The articles cut into chunks of about 500 characters, for the search index.
import dlt
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, StringType

CHUNK_SIZE = 500


def split_text(text, size=CHUNK_SIZE):
    """Cut a text into pieces of at most ``size`` characters, on paragraph breaks when possible."""
    pieces, current = [], ""
    for paragraph in (text or "").split("\n\n"):
        # a paragraph longer than size is cut into slices of at most size characters
        for start in range(0, max(len(paragraph), 1), size):
            part = paragraph[start:start + size]
            if current and len(current) + len(part) > size:
                pieces.append(current.strip())
                current = ""
            current += part + "\n\n"
    if current.strip():
        pieces.append(current.strip())
    return pieces


chunk_udf = F.udf(split_text, ArrayType(StringType()))


@dlt.table
@dlt.expect_or_drop("has_chunk", "chunk IS NOT NULL")
def silver_chunks():
    docs = dlt.read("docs_current")
    return (
        docs.withColumn("chunk", F.explode_outer(chunk_udf("body")))
        .withColumn("chunk_id", F.sha2(F.concat_ws("|", "path", "chunk"), 256))
        .select("chunk_id", "path", "chunk", "modified_at")
    )
