
def chunk_file(
    content: str,
    chunk_size: int = 50,
    overlap: int = 10
) -> list[dict]:
    """
    Divide source code into smaller chunks.

    chunk_size: Maximum number of lines per chunk.
    overlap: Number of lines shared between consecutive chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1")

    lines = content.splitlines()
    chunks = []

    start = 0

    while start < len(lines):
        end = min(start + chunk_size, len(lines))

        chunk_content = "\n".join(lines[start:end])

        chunks.append({
            "content": chunk_content,
            "start_line": start + 1,
            "end_line": end
        })

        if end == len(lines):
            break

        start = end - overlap

    return chunks
