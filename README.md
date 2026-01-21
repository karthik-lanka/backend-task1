RAG Backend API
===============

This is a **backend-only** Retrieval Augmented Generation (RAG) API service built with **FastAPI**, **Pinecone**, and **Google Gemini**. It exposes JSON-only endpoints suitable for local development and future frontend integration.

Running the Application
-----------------------

From the project root, install Python dependencies and start the FastAPI server:

```bash
pip install -r requirements.txt

uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

The server will run on port `5000`.

Windows (PowerShell)
--------------------

You can also run:

```powershell
.\run.ps1
```

API Documentation
-----------------

- **Swagger UI**: Visit `http://localhost:5000/docs` for interactive OpenAPI docs.
- **ReDoc**: Visit `http://localhost:5000/redoc` for an alternative documentation view.
- **Postman Testing**: See `POSTMAN.md` for step-by-step examples using Postman.

Architecture
------------

- **Framework**: FastAPI (Python)
- **Vector DB**: Pinecone
- **LLM & Embeddings**: Google Gemini
- **File Parsing**: PyPDF2 (PDF), docx2txt (DOCX)
- **CORS**: Enabled for all origins (for future UI integration)

Environment Variables
---------------------

Set the following environment variables before running the server:

- `GEMINI_API_KEY` – API key for Google Gemini
- `PINECONE_API_KEY` – API key for Pinecone
- `PINECONE_INDEX_NAME` – Pinecone index name to use for storing embeddings

Endpoints
---------

- `POST /rag/upload_and_query` – Upload a document (PDF, DOCX, TXT), index it, and optionally ask one or more questions in a single call.
- `POST /rag/query` – Ask one or more questions about an already indexed document (by `doc_id`), or across all documents if `doc_id` is omitted.

