import google.generativeai as genai
import os

def embed_text(text: str) -> list[float]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set")
    
    genai.configure(api_key=api_key)
    
    # Gemini embedding model
    model = "models/embedding-001"
    
    result = genai.embed_content(
        model=model,
        content=text,
        task_type="retrieval_document",
        title="Embedding of chunk"
    )
    
    return result['embedding']
