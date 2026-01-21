import logging
import os
from typing import List

from dotenv import load_dotenv
from google import genai

# Load environment variables from .env, if present
load_dotenv()

logger = logging.getLogger("rag-embedder")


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


def embed_text(text: str) -> List[float]:
    """
    Embed a single text string using Gemini embeddings.

    - Validates input is non-empty and not excessively large.
    - Returns the embedding vector as a Python list[float].
    """
    if not isinstance(text, str):
        raise ValueError("Text for embedding must be a string.")

    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Text for embedding must be a non-empty string.")

    # Simple length guard to avoid excessively large inputs
    max_chars = 16_000
    if len(cleaned) > max_chars:
        raise ValueError(
            f"Text for embedding is too long ({len(cleaned)} characters). "
            f"Maximum allowed is {max_chars} characters per chunk."
        )

    client = _get_gemini_client()

    try:
        response = client.embeddings.create(
            model="models/text-embedding-004",
            input=cleaned,
        )
    except Exception as e:
        logger.exception("Gemini embedding request failed: %s", e)
        raise RuntimeError("Gemini embedding request failed.") from e

    # Response shape depends on client version; handle common structures:
    vector: List[float]
    if hasattr(response, "data") and response.data:
        # e.g. response.data[0].embedding
        embedding_obj = response.data[0]
        vector = list(getattr(embedding_obj, "embedding", []))
    elif hasattr(response, "embedding"):
        vector = list(response.embedding)
    elif isinstance(response, dict):
        # Fallback for dict-like responses
        if "data" in response and response["data"]:
            vector = list(response["data"][0].get("embedding", []))
        else:
            vector = list(response.get("embedding", []))
    else:
        raise RuntimeError("Unexpected format from Gemini embeddings API.")

    if not vector:
        logger.error("Received empty embedding vector from Gemini.")
        raise RuntimeError("Received empty embedding vector from Gemini.")

    return vector
