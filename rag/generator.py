import google.generativeai as genai
import os

def generate_answer(question: str, context: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set")
    
    genai.configure(api_key=api_key)
    
    model = genai.GenerativeModel('gemini-pro')
    
    prompt = f"""
    You are a helpful assistant. Answer the question based ONLY on the provided context.
    
    Context:
    {context}
    
    Question:
    {question}
    
    Answer:
    """
    
    response = model.generate_content(prompt)
    return response.text
