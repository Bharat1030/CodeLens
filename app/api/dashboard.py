
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from sqlalchemy import func

from app.db.dependencies import get_db
from app.db.models import Repository, File, Chunk


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):

    total_repositories = (
        db.query(func.count(Repository.id)).scalar() or 0
    )

    total_files = (
        db.query(func.count(File.id)).scalar() or 0
    )

    total_chunks = (
        db.query(func.count(Chunk.id)).scalar() or 0
    )

    total_embeddings = (
        db.query(func.count(Chunk.id))
        .filter(Chunk.embedding.is_not(None))
        .scalar() or 0
    )

    return {
        "total_repositories": total_repositories,
        "total_files": total_files,
        "total_chunks": total_chunks,
        "total_embeddings": total_embeddings
    }
