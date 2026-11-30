"""Cutting help-center articles into chunks for the search index."""

CHUNK_SIZE = 500


def split_text(text, size=CHUNK_SIZE):
    """Cut a text into pieces of at most ``size`` characters, on paragraph breaks when possible."""
    pieces, current = [], ""
    for paragraph in (text or "").split("\n\n"):
        if current and len(current) + len(paragraph) > size:
            pieces.append(current.strip())
            current = ""
        current += paragraph + "\n\n"
    if current.strip():
        pieces.append(current.strip())
    return pieces
