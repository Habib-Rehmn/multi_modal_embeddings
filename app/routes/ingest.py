from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import IngestionJob
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/api/ingest", tags=["ingest"])


@router.post("/upload")
async def upload_files(
    background_tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    service = IngestionService()
    created = []

    for upload in files:
        try:
            file_bytes = await upload.read()

            file_id, job_id = service.register_upload(
                db=db,
                original_name=upload.filename or "upload",
                mime_type=upload.content_type or "",
                file_bytes=file_bytes,
            )

            background_tasks.add_task(service.run_job, job_id)

            created.append(
                {
                    "file_id": file_id,
                    "job_id": job_id,
                    "file_name": upload.filename,
                }
            )

        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    return {"created": created}


@router.get("/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "id": job.id,
        "file_id": job.file_id,
        "status": job.status,
        "progress": job.progress,
        "message": job.message,
        "error_message": job.error_message,
    }