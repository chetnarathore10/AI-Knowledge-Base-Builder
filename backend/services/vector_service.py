from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)
from typing import List, Dict, Any, Optional
import uuid
from config import get_settings
from services.embedding_service import get_embedding_dimension

settings = get_settings()

_client: Optional[QdrantClient] = None


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
    return _client


def ensure_collection() -> None:
    """Create Qdrant collection if it doesn't exist."""
    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if settings.collection_name not in existing:
        client.create_collection(
            collection_name=settings.collection_name,
            vectors_config=VectorParams(
                size=get_embedding_dimension(),
                distance=Distance.COSINE,
            ),
        )


def upsert_chunks(
    doc_id: str,
    chunks: List[Dict[str, Any]],
    embeddings: List[List[float]],
    filename: str,
) -> int:
    """Store chunk embeddings with metadata in Qdrant. Returns number of points stored."""
    client = get_client()
    ensure_collection()

    points = []
    for chunk, embedding in zip(chunks, embeddings):
        point_id = str(uuid.uuid4())
        points.append(
            PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "doc_id": doc_id,
                    "filename": filename,
                    "text": chunk["text"],
                    "page": chunk["page"],
                    "chunk_index": chunk["chunk_index"],
                },
            )
        )

    client.upsert(collection_name=settings.collection_name, points=points)
    return len(points)


def search(
    query_vector: List[float],
    top_k: int = None,
    doc_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Search for similar vectors in Qdrant.
    Optionally filter by doc_id.
    Returns list of payload dicts with score.
    """
    client = get_client()
    top_k = top_k or settings.top_k

    query_filter = None
    if doc_id:
        query_filter = Filter(
            must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
        )

    results = client.search(
        collection_name=settings.collection_name,
        query_vector=query_vector,
        limit=top_k,
        query_filter=query_filter,
        with_payload=True,
    )

    return [
        {
            "score": hit.score,
            "text": hit.payload.get("text", ""),
            "page": hit.payload.get("page"),
            "filename": hit.payload.get("filename", ""),
            "doc_id": hit.payload.get("doc_id", ""),
            "chunk_index": hit.payload.get("chunk_index"),
        }
        for hit in results
    ]


def list_documents() -> List[Dict[str, Any]]:
    """
    Return a deduplicated list of uploaded documents.
    Each entry has doc_id and filename.
    """
    client = get_client()
    ensure_collection()

    seen_docs: Dict[str, str] = {}
    offset = None

    while True:
        records, next_offset = client.scroll(
            collection_name=settings.collection_name,
            limit=200,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        for record in records:
            doc_id = record.payload.get("doc_id")
            filename = record.payload.get("filename", "Unknown")
            if doc_id and doc_id not in seen_docs:
                seen_docs[doc_id] = filename

        if next_offset is None:
            break
        offset = next_offset

    return [{"doc_id": k, "filename": v} for k, v in seen_docs.items()]


def delete_document(doc_id: str) -> int:
    """Delete all vectors associated with a document. Returns deleted count."""
    client = get_client()
    result = client.delete(
        collection_name=settings.collection_name,
        points_selector=Filter(
            must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
        ),
    )
    return result.status
