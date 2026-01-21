from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Union
import logging
import uvicorn

# Import RAG modules
from rag.chunker import chunk_text
from rag.embedder import embed_text
from rag.retriever import index_chunks, retrieve_chunks
from rag.generator import generate_answer
from utils.pdf_reader import extract_text_from_pdf
from utils.docx_reader import extract_text_from_docx


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)
logger = logging.getLogger("rag-backend")


app = FastAPI(
    title="RAG Backend API",
    description="Backend-only RAG API using FastAPI, Pinecone, and Gemini",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    """Request body for querying an already indexed document."""

    questions: Union[List[str], str] = Field(
        ...,
        description="Questions about the document. Can be a JSON array of strings or a single comma-separated string.",
    )
    doc_id: Optional[str] = Field(
        None,
        description="ID of the indexed document. If omitted, queries run across all documents.",
    )


class QueryResponse(BaseModel):
    """Response for /rag/query containing answers for each question."""

    answers: List[dict]


class UploadAndQueryResponse(BaseModel):
    """Response for /rag/upload_and_query with indexing status and optional answers."""

    status: str
    chunks: int
    doc_id: str
    answers: List[dict]


def _normalize_questions(questions: Optional[Union[List[str], str]]) -> List[str]:
    """Normalize questions from JSON array or comma-separated string."""
    if not questions:
        return []

    if isinstance(questions, list):
        return [q for q in questions if q and q.strip()]

    # String input: try JSON first, then fall back to comma-separated
    raw = questions.strip()
    if not raw:
        return []

    try:
        import json

        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(q).strip() for q in parsed if str(q).strip()]
    except Exception:
        # Not JSON; treat as comma-separated
        pass

    return [q.strip() for q in raw.split(",") if q.strip()]


@app.post(
    "/rag/upload_and_query",
    response_model=UploadAndQueryResponse,
    summary="Upload a document, index it, and optionally answer questions",
)
async def upload_and_query(
    file: UploadFile = File(..., description="Document file (PDF, DOCX, or TXT)."),
    doc_id: Optional[str] = Form(
        None,
        description="Optional document ID. If omitted, the filename will be used.",
    ),
    questions: Optional[str] = Form(
        None,
        description="Questions as JSON array string or comma-separated string. If omitted, the document is only indexed.",
    ),
):
    """
    Upload a document for indexing and optionally ask questions about it.

    - **file**: PDF, DOCX, or TXT file (sent as `multipart/form-data`).
    - **doc_id** (optional): Explicit document ID; defaults to the filename if not provided.
    - **questions** (optional): JSON array string or comma-separated questions. If omitted, the endpoint only indexes the document.
    """
    # Determine doc_id
    if not doc_id:
        doc_id = file.filename

    logger.info("Uploading and indexing document doc_id=%s filename=%s", doc_id, file.filename)

    # Extract text based on file type
    filename_lower = file.filename.lower()
    try:
        if filename_lower.endswith(".pdf"):
            text = await extract_text_from_pdf(file)
        elif filename_lower.endswith(".docx"):
            text = await extract_text_from_docx(file)
        elif filename_lower.endswith(".txt"):
            content = await file.read()
            text = content.decode("utf-8", errors="ignore")
        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file format. Use PDF, DOCX, or TXT.",
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Failed to extract text from uploaded file: %s", e)
        raise HTTPException(
            status_code=500,
            detail="Failed to extract text from uploaded file.",
        )

    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from file.")

    # Chunk text
    chunks = chunk_text(text)
    logger.info("Document chunked into %d chunks for doc_id=%s", len(chunks), doc_id)

    # Embed and index
    try:
        embeddings = [embed_text(chunk) for chunk in chunks]
    except Exception as e:
        logger.exception("Embedding failed (Gemini error): %s", e)
        raise HTTPException(
            status_code=502,
            detail="Embedding service (Gemini) failed while processing the document.",
        )

    try:
        index_chunks(chunks, embeddings, doc_id)
    except Exception as e:
        logger.exception("Indexing failed (Pinecone error): %s", e)
        raise HTTPException(
            status_code=502,
            detail="Vector database (Pinecone) failed while indexing the document.",
        )

    # Parse questions (if any)
    question_list = _normalize_questions(questions)

    # If no questions: just index
    if not question_list:
        logger.info("Indexed document doc_id=%s with no questions", doc_id)
        return {
            "status": "indexed",
            "chunks": len(chunks),
            "doc_id": doc_id,
            "answers": [],
        }

    # Perform queries
    answers = []
    for question in question_list:
        try:
            question_embedding = embed_text(question)
        except Exception as e:
            logger.exception("Embedding failed for question (Gemini error): %s", e)
            raise HTTPException(
                status_code=502,
                detail="Embedding service (Gemini) failed while processing the question.",
            )

        try:
            retrieved_chunks = retrieve_chunks(question_embedding, doc_id)
        except Exception as e:
            logger.exception("Retrieval failed (Pinecone error): %s", e)
            raise HTTPException(
                status_code=502,
                detail="Vector database (Pinecone) failed while retrieving context.",
            )

        if not retrieved_chunks:
            answers.append(
                {
                    "question": question,
                    "answer": "No relevant context found.",
                    "context": "",
                    "source_chunks": [],
                }
            )
            continue

        context = "\n\n".join(retrieved_chunks)
        try:
            answer = generate_answer(question, context)
        except Exception as e:
            logger.exception("Answer generation failed (Gemini error): %s", e)
            raise HTTPException(
                status_code=502,
                detail="Generation service (Gemini) failed while creating the answer.",
            )

        answers.append(
            {
                "question": question,
                "answer": answer,
                "context": context,
                "source_chunks": retrieved_chunks,
            }
        )

    logger.info(
        "Indexed and answered %d questions for doc_id=%s", len(answers), doc_id
    )
    return {
        "status": "indexed",
        "chunks": len(chunks),
        "doc_id": doc_id,
        "answers": answers,
    }


@app.post(
    "/rag/query",
    response_model=QueryResponse,
    summary="Query an already indexed document",
)
async def query_document(request: QueryRequest):
    """
    Query an already indexed document by `doc_id`.

    - **questions**: JSON array of strings or comma-separated string.
    - **doc_id** (optional): If omitted, the query runs across all indexed documents.
    """
    question_list = _normalize_questions(request.questions)
    if not question_list:
        raise HTTPException(
            status_code=400,
            detail="No questions provided. Provide at least one question.",
        )

    logger.info(
        "Querying doc_id=%s with %d questions",
        request.doc_id,
        len(question_list),
    )

    results = []
    for question in question_list:
        try:
            question_embedding = embed_text(question)
        except Exception as e:
            logger.exception("Embedding failed for question (Gemini error): %s", e)
            raise HTTPException(
                status_code=502,
                detail="Embedding service (Gemini) failed while processing the question.",
            )

        try:
            retrieved_chunks = retrieve_chunks(question_embedding, request.doc_id)
        except Exception as e:
            logger.exception("Retrieval failed (Pinecone error): %s", e)
            raise HTTPException(
                status_code=502,
                detail="Vector database (Pinecone) failed while retrieving context.",
            )

        if not retrieved_chunks:
            results.append(
                {
                    "question": question,
                    "answer": "No relevant context found.",
                    "context": "",
                    "source_chunks": [],
                }
            )
            continue

        context = "\n\n".join(retrieved_chunks)
        try:
            answer = generate_answer(question, context)
        except Exception as e:
            logger.exception("Answer generation failed (Gemini error): %s", e)
            raise HTTPException(
                status_code=502,
                detail="Generation service (Gemini) failed while creating the answer.",
            )

        results.append(
            {
                "question": question,
                "answer": answer,
                "context": context,
                "source_chunks": retrieved_chunks,
            }
        )

    logger.info("Answered %d questions for doc_id=%s", len(results), request.doc_id)
    return {"answers": results}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
