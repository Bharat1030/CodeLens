from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.db.models import Repository, File, Chunk
from app.ingestion.github_loader import clone_repository
from app.ingestion.file_scanner import scan_repository
from app.ingestion.chunker import chunk_file
from app.ingestion.embedder import generate_embeddings

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Ingestion"]
)


@router.post("/{repository_id}/ingest")
def ingest_repository(
    repository_id: int,
    db: Session = Depends(get_db)
):
    repository = (
        db.query(Repository)
        .filter(Repository.id == repository_id)
        .first()
    )

    if not repository:
        raise HTTPException(
            status_code=404,
            detail="Repository not found"
        )

    try:
        # Step 1: Clone repository
        local_path = clone_repository(
            repository.repo_url,
            repository.id
        )

        # Step 2: Scan files
        scanned_files = scan_repository(local_path)

        # Step 3: Remove previous records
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

        total_chunks = 0
        total_files = 0

        # Step 4: Process files
        for file_info in scanned_files:
            file_path = Path(local_path) / file_info["file_path"]

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )
            except OSError:
                continue

            new_file = File(
                repository_id=repository.id,
                file_path=file_info["file_path"],
                language=file_info["language"]
            )

            db.add(new_file)
            db.flush()

            total_files += 1

            # Step 5: Generate code chunks
            generated_chunks = chunk_file(
                content,
                chunk_size=50,
                overlap=10
            )

            # Step 6: Generate embeddings in a batch
            embeddings = generate_embeddings(
                [chunk["content"] for chunk in generated_chunks]
            )

            # Step 7: Save chunks and embeddings
            chunk_records = [
                Chunk(
                    file_id=new_file.id,
                    content=chunk["content"],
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
            total_chunks += len(chunk_records)

        # Step 8: Commit everything
        db.commit()

        return {
            "message": "Repository ingested successfully",
            "repository_id": repository.id,
            "repository_name": repository.name,
            "total_files": total_files,
            "total_chunks": total_chunks,
            "total_embeddings": total_chunks,
            "local_path": local_path
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise