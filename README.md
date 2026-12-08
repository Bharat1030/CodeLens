# CodeLens — AI-Powered Codebase Intelligence Platform

CodeLens is an AI-powered codebase intelligence platform that helps developers understand, search, and explore source code using semantic search, keyword search, and Retrieval-Augmented Generation (RAG).

It indexes source code, generates vector embeddings, retrieves relevant code snippets, and provides answers with source references.

## Features

- **Repository Management:** Register and manage code repositories.
- **Code Ingestion:** Scan repositories, read source files, and divide code into smaller chunks.
- **Semantic Search:** Find code using vector embeddings and cosine similarity.
- **Keyword Search:** Search source code using PostgreSQL full-text search.
- **Hybrid Search:** Combine semantic and keyword search using Reciprocal Rank Fusion (RRF).
- **AI Code Assistant:** Ask questions about your indexed codebase.
- **Source References:** View relevant file paths, line numbers, and retrieval scores.
- **Dashboard:** Monitor repositories, files, chunks, and embeddings.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL 16 |
| Vector Database | pgvector |
| Embedding Model | BAAI/bge-small-en-v1.5 |
| Embedding Library | SentenceTransformers |
| AI Model Runtime | Ollama |
| Local LLM | llama3.2:1b |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |

## System Architecture

```text
             Code Repository
                    |
                    v
             Repository Scanner
                    |
                    v
               File Reader
                    |
                    v
               Code Chunker
                    |
                    v
           Embedding Generation
                    |
                    v
          PostgreSQL + pgvector
                    |
                    v
              User Query
                    |
                    v
              Hybrid Search
              /           \
             v             v
        Vector Search   Keyword Search
             \             /
              v           v
          Reciprocal Rank Fusion
                    |
                    v
            Relevant Code Chunks
                    |
                    v
             Context Construction
                    |
                    v
          RAG / Ollama Answer Generation
                    |
                    v
          Answer with Source References
```

## How RAG Works

CodeLens uses Retrieval-Augmented Generation (RAG) to answer questions about source code.

1. The user submits a question.
2. The system retrieves relevant code chunks using hybrid search.
3. Vector search finds semantically similar code.
4. Keyword search finds matching terms using PostgreSQL full-text search.
5. Reciprocal Rank Fusion combines the search rankings.
6. Retrieved code is assembled into context.
7. The system uses a deterministic answer for supported questions or sends the context to Ollama for other questions.
8. The API returns the answer and source references.

## Embedding Generation

CodeLens uses `BAAI/bge-small-en-v1.5` through SentenceTransformers.

- Embedding dimension: 384
- Embeddings are normalized.
- Source code is divided into smaller chunks.
- Local ingestion currently uses a chunk size of 50 lines and an overlap of 10 lines.
- Embeddings are stored in PostgreSQL using pgvector.

## Installation and Setup

The following instructions are for Windows PowerShell.

### Prerequisites

Install the following:

- Python 3.11
- Node.js and npm
- Git
- Docker Desktop
- Ollama

### 1. Clone the Repository

```powershell
git clone https://github.com/Bharat1030/CodeLens.git
cd codelens
```

Replace the placeholder with your actual GitHub repository URL.

### 2. Create a Python Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Configure the database connection in `.env`:

```env
DATABASE_URL=postgresql+psycopg://codelens_user:codelens_password@127.0.0.1:5433/codelens
```

These credentials match the local Docker Compose configuration. Change them before using the project in a shared or production environment.

### 5. Start PostgreSQL with pgvector

Make sure Docker Desktop is running.

```powershell
docker compose up -d
```

Check the container:

```powershell
docker ps
```

### 6. Run Database Migrations

```powershell
alembic upgrade head
```

### 7. Install and Start Ollama

Install Ollama, then download the configured model:

```powershell
ollama pull llama3.2:1b
```

Make sure the Ollama service is running.

### 8. Start the Backend

From the project root:

```powershell
uvicorn app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 9. Start the Frontend

Open another PowerShell terminal:

```powershell
cd codelens
npm install
npm run dev
```

Frontend:

`http://localhost:5173/`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend and database health |
| GET | `/repositories/` | List repositories |
| POST | `/repositories/` | Register a repository |
| POST | `/repositories/local-ingest` | Ingest a local repository |
| GET | `/dashboard/stats` | Retrieve dashboard statistics |
| GET | `/hybrid-search/` | Search indexed code |
| GET | `/ask/` | Ask questions about the codebase |

See the interactive Swagger documentation at `/docs` for request parameters and schemas.

## Project Structure

```text
codelens/
|
|-- app/
|   |-- agent/
|   |   |-- llm.py
|   |   |-- rag.py
|   |
|   |-- api/
|   |-- db/
|   |-- ingestion/
|   |-- retrieval/
|   |-- main.py
|
|-- migrations/
|-- public/
|-- src/
|-- data/
|-- docker-compose.yml
|-- alembic.ini
|-- requirements.txt
|-- package.json
|-- .env.example
|-- .gitignore
|-- README.md
```

## Testing

Verify backend health:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Test hybrid search:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/hybrid-search/?query=hybrid_search&limit=5"
```

Test the RAG assistant:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/ask/?query=Explain%20hybrid%20search%20in%20CodeLens&limit=5"
```

Build the frontend:

```powershell
npm run build
```

## Future Improvements

- GitHub repository cloning and automated ingestion workflow.
- Improved LLM response quality and context management.
- Authentication and user-specific repositories.
- Cloud deployment.
- Advanced code navigation and repository analytics.
- Automated testing and CI/CD integration.

## Version

**CodeLens v1.0.0**

## Author

Developed as an AI-powered codebase intelligence project.

