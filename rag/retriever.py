from pinecone import Pinecone, ServerlessSpec
import os
import uuid

def get_pinecone_client():
    api_key = os.getenv("PINECONE_API_KEY")
    if not api_key:
        raise ValueError("PINECONE_API_KEY not set")
    return Pinecone(api_key=api_key)

def index_chunks(chunks: list[str], embeddings: list[list[float]], doc_id: str):
    pc = get_pinecone_client()
    index_name = os.getenv("PINECONE_INDEX_NAME")
    if not index_name:
        raise ValueError("PINECONE_INDEX_NAME not set")
    
    index = pc.Index(index_name)
    
    vectors = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        chunk_id = f"{doc_id}_{i}"
        metadata = {
            "text": chunk,
            "doc_id": doc_id
        }
        vectors.append((chunk_id, embedding, metadata))
    
    # Upsert in batches (simple implementation)
    index.upsert(vectors=vectors)

def retrieve_chunks(query_embedding: list[float], doc_id: str = None, top_k: int = 5) -> list[str]:
    pc = get_pinecone_client()
    index_name = os.getenv("PINECONE_INDEX_NAME")
    if not index_name:
        raise ValueError("PINECONE_INDEX_NAME not set")
    
    index = pc.Index(index_name)
    
    filter_dict = {}
    if doc_id:
        filter_dict["doc_id"] = doc_id
        
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        filter=filter_dict if filter_dict else None
    )
    
    retrieved_texts = []
    for match in results.matches:
        if match.metadata and "text" in match.metadata:
            retrieved_texts.append(match.metadata["text"])
            
    return retrieved_texts
