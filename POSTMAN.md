# Testing the RAG API with Postman

This guide explains how to test the RAG Backend API using Postman.

## Prerequisites

- The backend server should be running on port 5000.
- Ensure no Node.js processes are interfering with port 5000.

## Endpoints

### 1. Upload Document

**URL**: `POST /rag/upload`
**Body**: `form-data`

| Key | Type | Value | Description |
|---|---|---|---|
| `file` | File | [Select a file] | The document to upload (PDF, DOCX, TXT) |
| `doc_id` | Text | `my_doc_1` | (Optional) Custom ID for the document |

**Response Example**:
```json
{
    "status": "indexed",
    "chunks": 12,
    "doc_id": "my_doc_1"
}
```

### 2. Query Document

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
1. In the Replit shell, run: `pkill -f node`
2. Restart your Python server: `python main.py` or `sh run.sh`
