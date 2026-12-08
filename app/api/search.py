from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.retrieval.vector_search import search_similar_chunks

router = APIRouter(
    prefix="/search",
    tags=["Semantic Search"]
)


@router.get("/")
def search_code(
    query: str,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    results = search_similar_chunks(
        db=db,
        query=query,
        limit=limit
    )

    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }