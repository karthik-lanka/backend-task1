# RAG Backend API

## Overview

This is a hybrid application combining a Python-based Retrieval Augmented Generation (RAG) API service with a Node.js/React frontend scaffold. The primary functionality is a backend-only RAG system that allows users to upload documents (PDF, DOCX, TXT), index them into a vector database, and query them using natural language questions powered by AI.

The RAG pipeline extracts text from documents, chunks it, generates embeddings, stores them in Pinecone, and uses Google Gemini to generate answers based on retrieved context.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture

**Python RAG Service (FastAPI)**
- Framework: FastAPI running on port 5000
- Entry point: `main.py`
- Modular RAG pipeline in `rag/` directory:
  - `chunker.py`: Splits text into overlapping chunks (~1000 chars, 150 overlap)
  - `embedder.py`: Generates embeddings using Google Gemini embedding model
  - `retriever.py`: Handles Pinecone vector storage and retrieval (top_k=5)
  - `generator.py`: Generates answers using Gemini Pro with retrieved context
- File parsing utilities in `utils/`:
  - `pdf_reader.py`: Extracts text from PDFs using PyPDF2
  - `docx_reader.py`: Extracts text from DOCX files using docx2txt

**API Endpoints**
- `POST /rag/upload`: Upload and index documents (multipart/form-data)
- `POST /rag/query`: Query indexed documents with natural language questions

**Node.js/Express Server**
- Secondary server structure in `server/` directory
- Uses Express with TypeScript
- Includes storage abstraction layer with in-memory implementation
- Configured for PostgreSQL via Drizzle ORM (not actively used by RAG service)

### Frontend Architecture

**React Application**
- Located in `client/` directory
- Built with Vite and React
- Uses shadcn/ui component library with Radix UI primitives
- Styled with Tailwind CSS
- State management via TanStack React Query
- Routing with Wouter
- Currently minimal (404 page placeholder)

### Data Flow

1. Document upload → Text extraction → Chunking → Embedding generation → Pinecone indexing
2. Query → Query embedding → Vector similarity search → Context retrieval → LLM answer generation

### Database Schema

- PostgreSQL schema defined in `shared/schema.ts` using Drizzle ORM
- Currently only has a `users` table (not used by RAG functionality)
- Migrations stored in `migrations/` directory

## External Dependencies

### AI/ML Services
- **Google Gemini**: LLM for answer generation (gemini-pro) and embeddings (embedding-001)
  - Requires `GEMINI_API_KEY` environment variable

### Vector Database
- **Pinecone**: Vector storage and similarity search
  - Requires `PINECONE_API_KEY` environment variable
  - Requires `PINECONE_INDEX_NAME` environment variable

### Database
- **PostgreSQL**: Configured via Drizzle ORM
  - Requires `DATABASE_URL` environment variable
  - Used by Node.js server, not the Python RAG service

### Key Python Packages
- FastAPI, uvicorn (web framework)
- PyPDF2 (PDF parsing)
- docx2txt (DOCX parsing)
- google-generativeai (Gemini SDK)
- pinecone-client (vector database)
- pydantic (data validation)

### Key Node.js Packages
- Express (web framework)
- Drizzle ORM (database)
- React, Vite (frontend)
- shadcn/ui, Radix UI, Tailwind CSS (UI components)
- TanStack React Query (data fetching)