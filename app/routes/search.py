from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import settings
from app.services.search_service import SearchService
from app.utils.file_utils import new_id, safe_filename

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("/text")
def search_text(
    query: str = Form(...),
    media_type: str = Form("all"),
    top_k: int = Form(8),
):
    service = SearchService()

    try:
        results = service.search_text(
            query=query,
            media_type=media_type,
            top_k=top_k,
        )
        return {
            "results": results,
            "min_relevance_score": settings.min_relevance_score,
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/file")
async def search_by_file(
    file: UploadFile = File(...),
    media_type: str = Form("all"),
    top_k: int = Form(8),
):
    temp_dir = settings.processed_dir / "query_uploads"
    temp_dir.mkdir(parents=True, exist_ok=True)

    temp_name = f"{new_id('query')}_{safe_filename(file.filename or 'query_file')}"
    temp_path = temp_dir / temp_name

    temp_path.write_bytes(await file.read())

    service = SearchService()

    try:
        results = service.search_file(
            file_path=str(temp_path),
            mime_type=file.content_type or None,
            media_type=media_type,
            top_k=top_k,
        )
        return {
            "results": results,
            "min_relevance_score": settings.min_relevance_score,
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
