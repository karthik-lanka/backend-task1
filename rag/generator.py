import logging
import os

from dotenv import load_dotenv
from google import genai

# Load environment variables from .env, if present
load_dotenv()

logger = logging.getLogger("rag-generator")


def _get_gemini_client() -> genai.Client:
    """Create and return a configured Gemini client."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY environment variable is not set. "
            "Please set it in your environment or .env file."
        )

    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        logger.exception("Failed to initialize Gemini client: %s", e)
        raise RuntimeError("Failed to initialize Gemini client.") from e

    return client


def generate_answer(question: str, context: str) -> str:
    """
    Generate an answer using Gemini based on the provided context and question.
    """
    if not question or not question.strip():
        raise ValueError("Question must be a non-empty string.")

    if not context or not context.strip():
        raise ValueError("Context must be a non-empty string.")

    client = _get_gemini_client()

    system_instruction = (
        "You are a helpful assistant. Answer the user's question based "
        "ONLY on the provided context. If the context does not contain "
        "the answer, say that you cannot answer from the given context."
    )

    try:
        response = client.responses.create(
            model="models/gemini-1.5-flash",
            system_instruction=system_instruction,
            contents=[
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                f"Context:\n{context}\n\n"
                                f"Question:\n{question}\n\n"
                                "Answer:"
                            )
                        }
                    ],
                }
            ],
        )
    except Exception as e:
        logger.exception("Gemini generation request failed: %s", e)
        raise RuntimeError("Gemini generation request failed.") from e

    # Extract text depending on client version / response shape
    text = ""
    try:
        if hasattr(response, "output_text"):
            text = response.output_text
        elif hasattr(response, "candidates") and response.candidates:
            # Fallback: concatenate candidate texts
            parts = []
            for candidate in response.candidates:
                if hasattr(candidate, "content") and getattr(candidate.content, "parts", None):
                    for part in candidate.content.parts:
                        if hasattr(part, "text"):
                            parts.append(part.text)
            text = "\n".join(parts).strip()
        elif isinstance(response, dict):
            # Very defensive fallback for dict-like responses
            text = response.get("output_text") or ""
    except Exception:
        # If parsing fails, log and fall back to empty string
        logger.exception("Failed to parse Gemini generation response.")
        text = ""

    if not text:
        logger.error("Received empty text from Gemini generation API.")
        raise RuntimeError("Received empty text from Gemini generation API.")

    return text
