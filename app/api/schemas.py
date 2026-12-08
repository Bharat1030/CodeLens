
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class RepositoryCreate(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=255
    )

    repo_url: HttpUrl

    description: str | None = None


class RepositoryResponse(BaseModel):
    id: int
    name: str
    repo_url: str
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
