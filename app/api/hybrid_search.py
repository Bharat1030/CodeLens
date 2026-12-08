from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.retrieval.hybrid_search import hybrid_search

router = APIRouter(
    prefix="/hybrid-search",
    tags=["Hybrid Search"]
)


@router.get("/")
def search_codebase(
    query: str,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    results = hybrid_search(
        db=db,
        query=query,
        limit=limit
    )

    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }
