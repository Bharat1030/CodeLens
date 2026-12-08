
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.agent.rag import generate_rag_answer

router = APIRouter(
    prefix="/ask",
    tags=["RAG Answer Generation"]
)


@router.get("/")
def ask_codebase(
    query: str,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    if limit < 1 or limit > 10:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 10"
        )

    try:
        return generate_rag_answer(
            db=db,
            query=query,
            limit=limit
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"RAG generation failed: {str(e)}"
        ) from e

