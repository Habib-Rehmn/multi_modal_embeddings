from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import FileAsset
from app.services.chroma_service import ChromaService

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/library")
def library_page(request: Request, db: Session = Depends(get_db)):
    files = db.query(FileAsset).order_by(FileAsset.created_at.desc()).all()

    return templates.TemplateResponse(
        request,
        "library.html",
        {
            "files": files,
        },
    )


@router.get("/library/{file_id}")
def file_detail_page(file_id: str, request: Request, db: Session = Depends(get_db)):
    asset = db.query(FileAsset).filter(FileAsset.id == file_id).first()

    if not asset:
        raise HTTPException(status_code=404, detail="File not found")

    records = ChromaService().get_by_file_id(file_id)

    return templates.TemplateResponse(
        request,
        "file_detail.html",
        {
            "asset": asset,
            "records": records,
        },
    )


@router.post("/api/library/{file_id}/delete")
def delete_file(file_id: str, db: Session = Depends(get_db)):
    asset = db.query(FileAsset).filter(FileAsset.id == file_id).first()

    if not asset:
        raise HTTPException(status_code=404, detail="File not found")

    ChromaService().delete_by_file_id(file_id)

    asset.status = "deleted"
    db.commit()

    return {"ok": True}
