from sqlalchemy.orm import Session

from app.db.models import Chunk, File
from app.ingestion.embedder import generate_embeddings


def search_similar_chunks(
    db: Session,
    query: str,
    limit: int = 5
) -> list[dict]:

    # Step 1: Convert question into an embedding
    query_embedding = generate_embeddings([query])[0]

    # Step 2: Calculate cosine distance
    distance = Chunk.embedding.cosine_distance(query_embedding)

    # Step 3: Search for the most similar chunks
    results = (
        db.query(
            Chunk.id,
            Chunk.content,
            Chunk.start_line,
            Chunk.end_line,
            File.file_path,
            File.language,
            distance.label("distance")
        )
        .join(File, Chunk.file_id == File.id)
        .filter(Chunk.embedding.isnot(None))
        .order_by(distance)
        .limit(limit)
        .all()
    )

    # Step 4: Format results
    return [
        {
            "chunk_id": result.id,
            "file_path": result.file_path,
            "language": result.language,
            "start_line": result.start_line,
            "end_line": result.end_line,
            "content": result.content,
            "similarity": round(1 - result.distance, 4)
        }
        for result in results
    ]