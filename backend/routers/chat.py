from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services import rag_service

router = APIRouter(tags=["chat"])


class AskRequest(BaseModel):
    question: str
    top_k: int = 5


@router.post("/ask")
async def ask_question(request: AskRequest):
    """Answer a question using RAG over uploaded documents."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        result = rag_service.answer(
            question=request.question,
            top_k=request.top_k,
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error generating answer: {str(e)}"
        )
