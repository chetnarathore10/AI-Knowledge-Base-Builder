import google.generativeai as genai
from typing import List
from config import get_settings

settings = get_settings()

# Configure once at module load
genai.configure(api_key=settings.gemini_api_key)

BATCH_SIZE = 100  # Gemini embedding API batch limit


def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of texts in batches.
    Returns a list of embedding vectors (one per text).
    """
    all_embeddings = []
    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i : i + BATCH_SIZE]
        result = genai.embed_content(
            model=settings.embedding_model,
            content=batch,
            task_type="retrieval_document",
        )
        all_embeddings.extend(result["embedding"])
    return all_embeddings


def embed_query(query: str) -> List[float]:
    """
    Generate an embedding for a single query string.
    Uses task_type='retrieval_query' for best retrieval performance.
    """
    result = genai.embed_content(
        model=settings.embedding_model,
        content=query,
        task_type="retrieval_query",
    )
    return result["embedding"]


def get_embedding_dimension() -> int:
    """Return the embedding dimension for the configured model."""
    # text-embedding-004 outputs 768-dim vectors
    return 768
