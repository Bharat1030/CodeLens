
from sqlalchemy.orm import Session

from app.agent.llm import generate_response
from app.retrieval.hybrid_search import hybrid_search


def generate_deterministic_answer(query: str) -> str | None:
    """
    Return verified answers for known implementation questions.
    Return None when the question needs general LLM processing.
    """

    normalized_query = query.lower()

    # 1. Complete RAG pipeline questions
    rag_keywords = [
        "rag pipeline",
        "complete rag",
        "retrieval augmented generation",
        "retrieval-augmented generation",
        "how does rag work",
        "rag architecture"
    ]

    if any(word in normalized_query for word in rag_keywords):
        return """
RAG stands for Retrieval-Augmented Generation.

CodeLens uses RAG to answer questions about source code
by retrieving relevant code chunks and providing them
as context to an AI language model.

The complete pipeline works as follows:

1. Repository Ingestion:
   The repository scanner identifies supported source files.
   The file reader extracts their contents.

2. Code Chunking:
   Source files are divided into smaller, overlapping chunks.
   The local ingestion pipeline currently uses:
   - Chunk size: 50 lines
   - Overlap: 10 lines

3. Embedding Generation:
   SentenceTransformers uses the
   BAAI/bge-small-en-v1.5 model to convert code chunks
   into normalized 384-dimensional vectors.

4. Database Storage:
   PostgreSQL stores repository information, file metadata,
   code chunks, and their embeddings.
   pgvector supports vector similarity search.

5. Hybrid Retrieval:
   When a user submits a question, CodeLens performs:
   - Vector search using cosine distance.
   - Keyword search using PostgreSQL full-text search.

   Reciprocal Rank Fusion (RRF) combines both result rankings
   to retrieve relevant code chunks.

6. Context Construction:
   The RAG component builds context from retrieved chunks.
   It includes file paths, programming languages,
   line numbers, and source code.

7. Answer Generation:
   The system first checks whether a deterministic answer
   exists for the question.
   For other questions, it sends the retrieved context
   and user query to the local Ollama llama3.2:1b model.

8. Response with Sources:
   The API returns the answer along with source references,
   including file paths, line numbers, chunk IDs,
   and RRF scores.

Complete Data Flow:

Repository
    -> File Scanning
    -> File Reading
    -> Code Chunking
    -> Embedding Generation
    -> PostgreSQL + pgvector
    -> Hybrid Retrieval
    -> Context Construction
    -> Answer Generation
    -> Response with Source References

Important Files:
- app/api/local_ingestion.py
- app/ingestion/chunker.py
- app/ingestion/embedder.py
- app/retrieval/hybrid_search.py
- app/agent/rag.py
- app/agent/llm.py
- app/api/ask.py

Note:
RAG means Retrieval-Augmented Generation, not
Rapid Answer Generation.
"""

    # 2. Complete architecture questions
    architecture_keywords = [
        "architecture",
        "overall design",
        "system design",
        "how is codelens built",
        "how does codelens work"
    ]

    if any(word in normalized_query for word in architecture_keywords):
        return """
CodeLens is an AI-powered Codebase Intelligence Platform
built using FastAPI, Python, PostgreSQL, pgvector,
SentenceTransformers, and Ollama.

Its architecture consists of the following layers:

1. API Layer:
   FastAPI exposes endpoints for repository ingestion,
   searching code, and asking questions.

2. Repository Ingestion Layer:
   CodeLens supports local repository ingestion and
   GitHub repository ingestion.

   The file scanner identifies supported files.
   The file reader extracts their source code.

3. Chunking Layer:
   Source files are divided into smaller overlapping chunks.
   The local ingestion pipeline currently uses a chunk size
   of 50 lines and an overlap of 10 lines.

4. Embedding Layer:
   SentenceTransformers uses BAAI/bge-small-en-v1.5
   to convert code chunks into normalized 384-dimensional
   numerical vectors.

5. Database Layer:
   PostgreSQL stores repository information, file metadata,
   code chunks, and their embeddings.
   pgvector supports vector similarity search.

6. Retrieval Layer:
   CodeLens uses two retrieval techniques:
   - Vector search uses cosine distance.
   - Keyword search uses PostgreSQL full-text search.

   Reciprocal Rank Fusion combines both result rankings
   and returns the most relevant code chunks.

7. AI Answer Generation Layer:
   The RAG component builds a prompt using retrieved code.
   Ollama runs the local llama3.2:1b model to generate
   answers for questions without deterministic handling.

8. Response Layer:
   The API returns the generated answer along with source
   references, including file paths, line numbers,
   chunk IDs, and RRF scores.

Important Files:
- app/main.py
- app/api/
- app/ingestion/
- app/retrieval/
- app/agent/rag.py
- app/agent/llm.py
- app/db/models.py
- docker-compose.yml
"""

    # 3. Hybrid search questions
    hybrid_keywords = [
        "hybrid search",
        "vector search",
        "keyword search",
        "reciprocal rank fusion",
        "rrf"
    ]

    if any(word in normalized_query for word in hybrid_keywords):
        return """
CodeLens combines vector search and keyword search using
Reciprocal Rank Fusion (RRF).

1. Vector search:
   search_similar_chunks() uses cosine distance between
   query embeddings and stored chunk embeddings.

2. Keyword search:
   search_keyword_chunks() uses PostgreSQL full-text search:
   to_tsvector(), plainto_tsquery(), @@ and ts_rank().

3. Reciprocal Rank Fusion:
   RRF score = sum(1 / (60 + rank))

   Each chunk receives a reciprocal-rank contribution
   from the vector and/or keyword result lists.

   If a chunk appears in both lists, both contributions
   are added.

4. Results are sorted by descending RRF score.

RRF combines ranks, not raw cosine similarity or keyword
relevance scores.

Relevant files:
- app/retrieval/hybrid_search.py
- app/retrieval/vector_search.py
- app/retrieval/keyword_search.py
"""

    # 4. Embedding and ingestion questions
    embedding_keywords = [
        "embedding",
        "embeddings",
        "vector generation",
        "generate vector",
        "embedding model"
    ]

    if any(word in normalized_query for word in embedding_keywords):
        return """
CodeLens generates numerical embeddings for source-code chunks
using the BAAI/bge-small-en-v1.5 model.

The process works as follows:

1. Repository scanning:
   scan_repository() identifies supported source files.

2. File reading:
   read_source_file() reads file contents and handles
   UTF-8 and UTF-16 encodings.

3. Chunking:
   chunk_file() divides source code into smaller chunks.
   The local ingestion implementation uses:
   - Chunk size: 50
   - Overlap: 10

4. Embedding generation:
   generate_embeddings() in app/ingestion/embedder.py
   passes the chunk texts to SentenceTransformers.

   It calls model.encode() with normalize_embeddings=True.

5. Vector output:
   The model produces normalized 384-dimensional vectors.
   The function converts them into Python lists using
   embeddings.tolist().

6. Database storage:
   Each generated vector is stored in the embedding field
   of its corresponding Chunk record in PostgreSQL with pgvector.

The query is also converted into an embedding during
vector search so it can be compared with stored chunk vectors
using cosine distance.

Relevant files:
- app/ingestion/embedder.py
- app/api/local_ingestion.py
- app/ingestion/chunker.py
- app/retrieval/vector_search.py
- app/db/models.py
"""

    return None


def generate_rag_answer(
    db: Session,
    query: str,
    limit: int = 5
) -> dict:

    results = hybrid_search(
        db=db,
        query=query,
        limit=limit
    )

    if not results:
        return {
            "query": query,
            "answer": "I couldn't find relevant code in this repository.",
            "sources": []
        }

    sources = []
    context_parts = []

    for index, result in enumerate(results, start=1):

        context_parts.append(
            f"""
SOURCE {index}
File: {result['file_path']}
Language: {result['language']}
Lines: {result['start_line']}-{result['end_line']}

CODE:
{result['content']}
"""
        )

        sources.append({
            "file_path": result["file_path"],
            "language": result["language"],
            "start_line": result["start_line"],
            "end_line": result["end_line"],
            "chunk_id": result["chunk_id"],
            "rrf_score": result["rrf_score"]
        })

    # Try deterministic answer generation first
    answer = generate_deterministic_answer(query)

    # Use Ollama for other questions
    if answer is None:

        context = "\n".join(context_parts)

        prompt = f"""
You are CodeLens, an AI codebase assistant.

RAG means Retrieval-Augmented Generation.
Never expand RAG as Rapid Answer Generation.

Answer using only the retrieved source code.

Rules:
1. Never invent implementation details.
2. Explain only what the code supports.
3. Mention relevant file names and line numbers.
4. If information is missing, say so.
5. Keep the answer concise.
6. Use normal Markdown without escaping its characters.

RETRIEVED CODE:
{context}

QUESTION:
{query}

Answer:
"""

        answer = generate_response(prompt)

    return {
        "query": query,
        "answer": answer,
        "sources": sources
    }
