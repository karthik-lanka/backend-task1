# RAG Backend API Deployment & Usage Guide

## Overview
A high-performance RAG (Retrieval-Augmented Generation) API service built with FastAPI, Pinecone, and Google Gemini.

## Prerequisites
- **Python 3.10+**
- **Pinecone Index**: Created with 768 dimensions (for Gemini `embedding-001`).
- **API Keys**:
  - `GEMINI_API_KEY`: From Google AI Studio.
  - `PINECONE_API_KEY`: From Pinecone Dashboard.
  - `PINECONE_INDEX_NAME`: Name of your vector index.

## Deployment Instructions

### 1. Environment Variables
Set the following secrets in your environment:
- `GEMINI_API_KEY`
- `PINECONE_API_KEY`
- `PINECONE_INDEX_NAME`

### 2. Run the Server
```bash
uvicorn main:app --host 0.0.0.0 --port 5000
```

## API Usage (Postman/Curl)

### Unified Upload and Query
**Endpoint**: `POST /rag/upload_and_query`  
**Body**: `form-data`

| Key | Type | Value | Description |
|---|---|---|---|
| `file` | File | [Select a file] | The document to upload (PDF, DOCX, TXT) |
| `doc_id` | Text | `my_doc_1` | (Optional) Custom ID for the document |
| `questions` | Text | `["What is the capital of France?", "When was the Eiffel Tower built?"]` | (Required) JSON array or comma-separated questions |

**Response Example**:
```json
{
    "status": "indexed",
    "chunks": 1,
    "doc_id": "test_document.txt",
    "answers": [
        {
            "question": "What is the capital of France?",
            "answer": "The capital of France is Paris.",
            "context": "...",
            "source_chunks": [...]
        }
    ]
}
```

### Query Existing Documents
**Endpoint**: `POST /rag/query`  
**Body**: `raw` (JSON)

```json
{
    "questions": [
        "What is the main topic of the document?",
        "What are the key conclusions?"
    ],
    "doc_id": "my_doc_1"
}
```

## Troubleshooting: Why am I getting HTML?
If you see HTML code starting with `<!DOCTYPE html>` in Postman, it means a frontend dev server or a cached Node.js process is still running and intercepting your request.

**Solution:**
1. In the Replit shell, run: `pkill -f node`
2. Restart your Python server: `uvicorn main:app --host 0.0.0.0 --port 5000`
