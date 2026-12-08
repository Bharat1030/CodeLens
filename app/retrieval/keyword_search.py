
from sqlalchemy import text
from sqlalchemy.orm import Session


def search_keyword_chunks(
    db: Session,
    query: str,
    limit: int = 5
) -> list[dict]:

    sql = text("""
        SELECT
            chunks.id AS chunk_id,
            chunks.content,
            chunks.start_line,
            chunks.end_line,
            files.file_path,
            files.language,

            (
                ts_rank(
                    to_tsvector('english', chunks.content),
                    plainto_tsquery('english', :query)
                )
                +
                2 * ts_rank(
                    to_tsvector(
                        'simple',
                        regexp_replace(files.file_path, '[^A-Za-z0-9]+', ' ', 'g')
                    ),
                    plainto_tsquery('simple', :query)
                )
            ) AS relevance

        FROM chunks

        JOIN files
            ON chunks.file_id = files.id

        WHERE
            to_tsvector('english', chunks.content)
                @@ plainto_tsquery('english', :query)

            OR

            to_tsvector(
                'simple',
                regexp_replace(files.file_path, '[^A-Za-z0-9]+', ' ', 'g')
            )
                @@ plainto_tsquery('simple', :query)

        ORDER BY relevance DESC

        LIMIT :limit
    """)

    results = db.execute(
        sql,
        {
            "query": query,
            "limit": limit
        }
    ).mappings().all()

    return [
        {
            "chunk_id": row["chunk_id"],
            "file_path": row["file_path"],
            "language": row["language"],
            "start_line": row["start_line"],
            "end_line": row["end_line"],
            "content": row["content"],
            "relevance": round(float(row["relevance"]), 4)
        }
        for row in results
    ]
