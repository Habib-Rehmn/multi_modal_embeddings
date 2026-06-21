from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import FileAsset, IngestionJob

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def dashboard(request: Request, db: Session = Depends(get_db)):
    total_files = db.query(FileAsset).count()
    indexed_files = db.query(FileAsset).filter(FileAsset.status == "indexed").count()
    failed_files = db.query(FileAsset).filter(FileAsset.status == "failed").count()
    recent_jobs = db.query(IngestionJob).order_by(IngestionJob.created_at.desc()).limit(8).all()

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "total_files": total_files,
            "indexed_files": indexed_files,
            "failed_files": failed_files,
            "vector_count": "-",
            "chroma_status": "Not checked",
            "recent_jobs": recent_jobs,
        },
    )


@router.get("/ingest")
def ingest_page(request: Request):
    return templates.TemplateResponse(request, "ingest.html")


@router.get("/search")
def search_page(request: Request):
    return templates.TemplateResponse(request, "search.html")


@router.get("/rag")
def rag_page(request: Request):
    return templates.TemplateResponse(request, "rag.html")
