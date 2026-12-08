
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import check_db_connection

from app.api.repositories import router as repository_router
from app.api.ingestion import router as ingestion_router
from app.api.local_ingestion import router as local_ingestion_router
from app.api.search import router as search_router
from app.api.hybrid_search import router as hybrid_search_router
from app.api.ask import router as ask_router
from app.api.dashboard import router as dashboard_router


app = FastAPI(
    title="CodeLens API",
    description="AI-powered Codebase Intelligence Platform",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(repository_router)
app.include_router(ingestion_router)
app.include_router(local_ingestion_router)
app.include_router(search_router)
app.include_router(hybrid_search_router)
app.include_router(ask_router)
app.include_router(dashboard_router)


@app.get("/")
def home():
    return {"message": "Welcome to CodeLens API"}


@app.get("/health")
def health_check():
    try:
        check_db_connection()
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
