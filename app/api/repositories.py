
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.db.models import Repository
from app.api.schemas import RepositoryCreate, RepositoryResponse


router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"]
)


@router.post(
    "/",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_repository(
    repository_data: RepositoryCreate,
    db: Session = Depends(get_db)
):
    existing_repository = (
        db.query(Repository)
        .filter(Repository.repo_url == str(repository_data.repo_url))
        .first()
    )

    if existing_repository:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Repository already exists"
        )

    new_repository = Repository(
        name=repository_data.name,
        repo_url=str(repository_data.repo_url),
        description=repository_data.description
    )

    db.add(new_repository)
    db.commit()
    db.refresh(new_repository)

    return new_repository


@router.get(
    "/",
    response_model=list[RepositoryResponse]
)
def get_repositories(
    db: Session = Depends(get_db)
):
    repositories = (
        db.query(Repository)
        .order_by(Repository.created_at.desc())
        .all()
    )

    return repositories
