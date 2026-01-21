# Testing the RAG API with Postman

This guide explains how to test the RAG Backend API using Postman.

## Prerequisites

- Python dependencies installed:

  ```bash
  pip install -r requirements.txt
  ```

- Environment variables set (or `environment.env` created) with:

  ```env
  GEMINI_API_KEY=...
  PINECONE_API_KEY=...
  PINECONE_INDEX_NAME=task1
  ```

- Backend server running locally on port `5000`:

  ```bash
  uvicorn main:app --reload --host 0.0.0.0 --port 5000
  ```

  or on Windows PowerShell:

  ```powershell
  .\run.ps1
  ```

## Endpoints

### 1. Upload and Query (Unified Endpoint)

**URL**: `POST /rag/upload_and_query`
**Body**: `form-data`

| Key | Type | Value | Description |
|---|---|---|---|
| `file` | File | [Select a file] | The document to upload (PDF, DOCX, TXT) |
| `doc_id` | Text | `my_doc_1` | (Optional) Custom ID for the document; if omitted, the filename is used |
| `questions` | Text | `["What is the main topic?", "Summarize it"]` or `What is the main topic?,Summarize it` | (Optional) JSON array string or comma-separated questions. If omitted, the endpoint only indexes the document. |

**Response Example**:
```json
{
    "status": "indexed",
    "chunks": 38,
    "doc_id": "UNIT-I (JAVA).txt",
    "answers": [
        {
            "question": "What is the main topic?",
            "answer": "...",
            "context": "...",
            "source_chunks": [...]
        }
    ]
}
```

### 2. Query Existing Document

**URL**: `POST /rag/query`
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

**Response Example**:
```json
{
    "answers": [
        {
            "question": "What is the main topic of the document?",
            "answer": "The document discusses...",
            "context": "...",
            "source_chunks": [...]
        },
        {
            "question": "What are the key conclusions?",
            "answer": "The key conclusions are...",
            "context": "...",
            "source_chunks": [...]
        }
    ]
}
```

## Troubleshooting: Why am I getting HTML?

If you see HTML code starting with `<!DOCTYPE html>` in Postman, it means a frontend dev server is still running and intercepting your request.

**Solution:**
1. Make sure no Node/Vite dev server is running on port 5000.
2. Start the Python backend only using:

   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 5000
   ```

