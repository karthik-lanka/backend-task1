from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import uvicorn
import shutil

# Import RAG modules
from rag.chunker import chunk_text
from rag.embedder import embed_text
from rag.retriever import index_chunks, retrieve_chunks
from rag.generator import generate_answer
from utils.pdf_reader import extract_text_from_pdf
from utils.docx_reader import extract_text_from_docx

app = FastAPI(title="RAG Backend API", description="Backend-only RAG API using FastAPI, Pinecone, and Gemini")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    questions: List[str]
    doc_id: Optional[str] = None

class QueryResponse(BaseModel):
    answers: List[dict]

class UploadResponse(BaseModel):
    status: str
    chunks: int
    doc_id: str

@app.post("/rag/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), doc_id: Optional[str] = None):
    # Determine doc_id
    if not doc_id:
        doc_id = file.filename

    # Extract text based on file type
    text = ""
    if file.filename.endswith(".pdf"):
        text = await extract_text_from_pdf(file)
    elif file.filename.endswith(".docx"):
        text = await extract_text_from_docx(file)
    elif file.filename.endswith(".txt"):
        content = await file.read()
        text = content.decode("utf-8")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Use PDF, DOCX, or TXT.")

    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from file.")

    # Chunk text
    chunks = chunk_text(text)

    # Embed and Index
    embeddings = []
    for chunk in chunks:
        emb = embed_text(chunk)
        embeddings.append(emb)
    
    # Store in Pinecone
    index_chunks(chunks, embeddings, doc_id)

    return {"status": "indexed", "chunks": len(chunks), "doc_id": doc_id}

@app.post("/rag/query", response_model=QueryResponse)
async def query_document(request: QueryRequest):
    results = []
    for question in request.questions:
        # Embed question
        question_embedding = embed_text(question)

        # Retrieve chunks
        retrieved_chunks = retrieve_chunks(question_embedding, request.doc_id)

        if not retrieved_chunks:
            results.append({
                "question": question,
                "answer": "No relevant context found.",
                "context": "",
                "source_chunks": []
            })
            continue

        # Generate answer
        context = "\n\n".join(retrieved_chunks)
        answer = generate_answer(question, context)

        results.append({
            "question": question,
            "answer": answer,
            "context": context,
            "source_chunks": retrieved_chunks
        })

    return {"answers": results}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
