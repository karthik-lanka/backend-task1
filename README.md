# RAG Backend API

This is a backend-only Retrieval Augmented Generation (RAG) API service built with FastAPI, Pinecone, and Gemini.

## Running the Application

To start the backend server, run the following command in the Replit shell:

```bash
sh run.sh
```

This will start the FastAPI server on port 5000.

**Note:** If the default "Start application" button runs a Node.js server, please stop it (or ignore it) and run `sh run.sh` manually.

## API Documentation

- **Swagger UI**: Access `http://localhost:5000/docs` (or your Replit URL + `/docs`) for interactive API documentation.
- **Postman Testing**: See [POSTMAN.md](./POSTMAN.md) for detailed instructions on how to test the API using Postman.

## Architecture

- **Framework**: FastAPI
- **Vector DB**: Pinecone
- **LLM & Embeddings**: Google Gemini
- **File Parsing**: PyPDF2 (PDF), docx2txt (DOCX)

## Endpoints

- `POST /rag/upload`: Upload and index a document.
- `POST /rag/query`: Ask a question about an indexed document.
