import google.generativeai as genai
from typing import List, Dict, Any
from config import get_settings
from services import embedding_service, vector_service

settings = get_settings()

SYSTEM_PROMPT = """You are a helpful AI assistant that answers questions based on provided document context.

Guidelines:
- Answer only based on the provided context. Do not make up information.
- If the context doesn't contain enough information to answer the question, say so clearly.
- Be concise but comprehensive.
- Reference specific parts of the documents when relevant.
- If multiple documents are referenced, acknowledge which document the information comes from.
"""


def answer(question: str, top_k: int = None) -> Dict[str, Any]:
    """
    Full RAG pipeline:
    1. Embed the question
    2. Search Qdrant for top-k relevant chunks
    3. Build context from retrieved chunks
    4. Ask Gemini with context + question
    5. Return answer + source citations
    """
    top_k = top_k or settings.top_k

    # Step 1: Embed the question
    query_vector = embedding_service.embed_query(question)

    # Step 2: Retrieve relevant chunks
    results = vector_service.search(query_vector, top_k=top_k)

    if not results:
        return {
            "answer": "I couldn't find any relevant information in the uploaded documents to answer your question.",
            "sources": [],
        }

    # Step 3: Build context
    context_parts = []
    for i, chunk in enumerate(results):
        context_parts.append(
            f"[Source {i+1}: {chunk['filename']}, Page {chunk['page']}]\n{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    # Step 4: Call Gemini
    model = genai.GenerativeModel(
        model_name=settings.chat_model,
        system_instruction=SYSTEM_PROMPT,
    )

    prompt = f"""Here is the relevant context from the documents:

{context}

---

Question: {question}

Please answer the question based on the context above."""

    response = model.generate_content(prompt)
    answer_text = response.text

    # Step 5: Build source references
    sources = [
        {
            "filename": r["filename"],
            "page": r["page"],
            "score": round(r["score"], 4),
            "excerpt": r["text"][:300] + ("..." if len(r["text"]) > 300 else ""),
        }
        for r in results
    ]

    return {"answer": answer_text, "sources": sources}
