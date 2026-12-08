
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.db.models import Repository, File, Chunk
from app.ingestion.file_scanner import scan_repository
from app.ingestion.chunker import chunk_file
from app.ingestion.embedder import generate_embeddings


router = APIRouter(
    prefix="/repositories",
    tags=["Local Repository Ingestion"]
)


class LocalIngestionRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    local_path: str = Field(min_length=1)


def read_source_file(file_path: Path) -> str:
    """
    Read source files safely, handling UTF-8 and UTF-16 encodings.
    Remove NUL characters before storing content in PostgreSQL.
    """

    raw_content = file_path.read_bytes()

    if raw_content.startswith((b"\xff\xfe", b"\xfe\xff")):
        content = raw_content.decode("utf-16", errors="ignore")

    elif raw_content.count(b"\x00") > len(raw_content) * 0.1:
        content = raw_content.decode("utf-16", errors="ignore")

    else:
        content = raw_content.decode("utf-8", errors="ignore")

    return content.replace("\x00", "")


@router.post("/local-ingest")
def ingest_local_repository(
    request: LocalIngestionRequest,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Validate local directory
        local_path = Path(request.local_path).expanduser().resolve()

        if not local_path.exists() or not local_path.is_dir():
            raise HTTPException(
                status_code=400,
                detail="Local directory does not exist"
            )

        # Step 2: Identify or create repository record
        local_url = "local://" + local_path.as_posix()

        repository = (
            db.query(Repository)
            .filter(Repository.repo_url == local_url)
            .first()
        )

        if not repository:
            repository = Repository(
                name=request.name,
                repo_url=local_url,
                description="Locally indexed repository"
            )
            db.add(repository)
            db.flush()
        else:
            repository.name = request.name

        # Step 3: Scan local project
        scanned_files = scan_repository(str(local_path))

        if not scanned_files:
            raise HTTPException(
                status_code=400,
                detail="No supported source files found"
            )

        # Step 4: Remove previously indexed data
        old_file_ids = (
            db.query(File.id)
            .filter(File.repository_id == repository.id)
        )

        db.query(Chunk).filter(
            Chunk.file_id.in_(old_file_ids)
        ).delete(synchronize_session=False)

        db.query(File).filter(
            File.repository_id == repository.id
        ).delete(synchronize_session=False)

        total_files = 0
        total_chunks = 0
        skipped_files = 0

        # Step 5: Read, chunk and embed files
        for file_info in scanned_files:
            file_path = local_path / file_info["file_path"]

            try:
                content = read_source_file(file_path)

            except (OSError, UnicodeError):
                skipped_files += 1
                continue

            if not content.strip():
                skipped_files += 1
                continue

            generated_chunks = chunk_file(
                content,
                chunk_size=50,
                overlap=10
            )

            if not generated_chunks:
                skipped_files += 1
                continue

            embeddings = generate_embeddings(
                [chunk["content"] for chunk in generated_chunks]
            )

            if len(embeddings) != len(generated_chunks):
                raise ValueError(
                    f"Embedding count mismatch for {file_info['file_path']}"
                )

            new_file = File(
                repository_id=repository.id,
                file_path=file_info["file_path"],
                language=file_info["language"]
            )

            db.add(new_file)
            db.flush()

            chunk_records = [
                Chunk(
                    file_id=new_file.id,
                    content=chunk["content"].replace("\x00", ""),
                    embedding=embedding,
                    start_line=chunk["start_line"],
                    end_line=chunk["end_line"]
                )
                for chunk, embedding in zip(
                    generated_chunks,
                    embeddings
                )
            ]

            db.add_all(chunk_records)

            total_files += 1
            total_chunks += len(chunk_records)

        # Step 6: Save indexed data
        db.commit()

        return {
            "message": "Local repository ingested successfully",
            "repository_id": repository.id,
            "repository_name": repository.name,
            "total_files": total_files,
            "total_chunks": total_chunks,
            "total_embeddings": total_chunks,
            "skipped_files": skipped_files,
            "local_path": str(local_path)
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Local ingestion failed: {str(error)}"
        ) from error
