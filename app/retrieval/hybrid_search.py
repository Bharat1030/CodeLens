
from sqlalchemy.orm import Session

from app.retrieval.vector_search import search_similar_chunks
from app.retrieval.keyword_search import search_keyword_chunks


def hybrid_search(
    db: Session,
    query: str,
    limit: int = 5,
    rrf_k: int = 60
) -> list[dict]:

    # Retrieve more candidates before final ranking
    candidate_limit = max(limit * 3, 15)

    # Step 1: Vector search
    vector_results = search_similar_chunks(
        db=db,
        query=query,
        limit=candidate_limit
    )

    # Step 2: Keyword search
    keyword_results = search_keyword_chunks(
        db=db,
        query=query,
        limit=candidate_limit
    )

    # Step 3: Combine rankings using RRF
    combined_results = {}

    for rank, result in enumerate(vector_results, start=1):
        chunk_id = result["chunk_id"]

        if chunk_id not in combined_results:
            combined_results[chunk_id] = {
                **result,
                "rrf_score": 0.0,
                "vector_rank": rank,
                "keyword_rank": None
            }

        combined_results[chunk_id]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

    for rank, result in enumerate(keyword_results, start=1):
        chunk_id = result["chunk_id"]

        if chunk_id not in combined_results:
            combined_results[chunk_id] = {
                **result,
                "rrf_score": 0.0,
                "vector_rank": None,
                "keyword_rank": rank
            }
        else:
            combined_results[chunk_id]["keyword_rank"] = rank

        combined_results[chunk_id]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

    # Step 4: Sort by combined RRF score
    ranked_results = sorted(
        combined_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    # Step 5: Return the best results
    return [
        {
            **result,
            "rrf_score": round(result["rrf_score"], 6)
        }
        for result in ranked_results[:limit]
    ]
