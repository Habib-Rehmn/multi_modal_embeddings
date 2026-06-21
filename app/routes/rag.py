from fastapi import APIRouter, Form, HTTPException

from app.services.rag_service import RagService

router = APIRouter(prefix="/api/rag", tags=["rag"])


@router.post("/ask")
def ask_rag(
    question: str = Form(...),
    media_type: str = Form("all"),
    top_k: int = Form(8),
):
    service = RagService()

    try:
        result = service.answer(
            question=question,
            media_type=media_type,
            top_k=top_k,
        )
        return result

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))