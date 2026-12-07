# The articles cut into chunks of about 500 characters, for the search index.
import dlt
from pyspark.sql import functions as F
from pyspark.sql.types import ArrayType, StringType

CHUNK_SIZE = 500


def split_text(text, size=CHUNK_SIZE):
    """Cut a text into pieces of at most ``size`` characters, on paragraph breaks when possible."""
    pieces, current = [], ""
    for paragraph in (text or "").split("\n\n"):
        # Paragraphs longer than size are cut into fixed-size slices so no piece exceeds size.
        for part in [paragraph[i:i + size] for i in range(0, len(paragraph), size)] or [""]:
            if current and len(current) + len(part) > size:
                pieces.append(current.strip())
                current = ""
            current += part + "\n\n"
    if current.strip():
        pieces.append(current.strip())
    return pieces


chunk_udf = F.udf(split_text, ArrayType(StringType()))


@dlt.table
@dlt.expect("has_chunk", "chunk IS NOT NULL")
def silver_chunks():
    docs = dlt.read("docs_current")
    return (
        docs.withColumn("chunk", F.explode_outer(chunk_udf("body")))
        .withColumn("chunk_id", F.sha2(F.concat_ws("|", "path", "chunk"), 256))
        .select("chunk_id", "path", "chunk", "modified_at")
    )
