from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.db.database import SessionLocal
from app.db.models import FileAsset, IngestionJob
from app.processors.audio_processor import process_audio_file
from app.processors.image_processor import process_image_file
from app.processors.pdf_processor import process_pdf_file
from app.processors.text_processor import process_text_file
from app.processors.video_processor import process_video_file
from app.schemas import RawChunk, VectorRecord
from app.services.chroma_service import ChromaService
from app.services.gemini_service import GeminiService
from app.utils.file_utils import (
    detect_media_type,
    guess_mime_type,
    new_id,
    relative_media_url,
    safe_filename,
)


class IngestionService:
    def __init__(self):
        self.gemini = GeminiService()
        self.chroma = ChromaService()

    def register_upload(
        self,
        db: Session,
        original_name: str,
        mime_type: str,
        file_bytes: bytes,
    ) -> tuple[str, str]:
        file_id = new_id("file")
        job_id = new_id("job")

        safe_name = safe_filename(original_name)
        stored_name = f"{file_id}_{safe_name}"

        media_type = detect_media_type(safe_name, mime_type)

        if media_type == "unknown":
            raise ValueError(f"Unsupported file type: {original_name}")

        max_bytes = settings.max_upload_mb * 1024 * 1024
        if len(file_bytes) > max_bytes:
            raise ValueError(f"File exceeds max upload size of {settings.max_upload_mb}MB")

        destination = settings.upload_dir / stored_name
        destination.write_bytes(file_bytes)

        asset = FileAsset(
            id=file_id,
            original_name=original_name,
            stored_name=stored_name,
            mime_type=mime_type or guess_mime_type(destination),
            media_type=media_type,
            source_path=str(destination),
            size_bytes=len(file_bytes),
            status="uploaded",
        )

        job = IngestionJob(
            id=job_id,
            file_id=file_id,
            status="queued",
            progress=0,
            message="Queued for ingestion",
        )

        db.add(asset)
        db.add(job)
        db.commit()

        return file_id, job_id

    def run_job(self, job_id: str) -> None:
        db = SessionLocal()

        try:
            job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
            if not job:
                return

            asset = db.query(FileAsset).filter(FileAsset.id == job.file_id).first()
            if not asset:
                job.status = "failed"
                job.error_message = "File asset not found"
                db.commit()
                return

            self._update(db, job, asset, "processing", 5, "Starting ingestion")

            raw_chunks = self._process_asset(asset)

            self._update(db, job, asset, "processing", 25, f"Created {len(raw_chunks)} chunks")

            records = []
            total = len(raw_chunks)

            for index, chunk in enumerate(raw_chunks):
                record = self._chunk_to_vector_record(chunk)
                records.append(record)

                progress = 25 + int(((index + 1) / max(total, 1)) * 65)
                self._update(db, job, asset, "processing", progress, f"Embedded {index + 1}/{total}")

                if len(records) >= 10:
                    self.chroma.add_records(records)
                    records = []

            if records:
                self.chroma.add_records(records)

            asset.total_chunks = total
            asset.status = "indexed"
            asset.updated_at = datetime.utcnow()

            job.status = "completed"
            job.progress = 100
            job.message = "Ingestion completed"
            job.updated_at = datetime.utcnow()

            db.commit()

        except Exception as exc:
            db.rollback()

            job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
            if job:
                job.status = "failed"
                job.error_message = str(exc)
                job.message = "Ingestion failed"
                job.updated_at = datetime.utcnow()

                asset = db.query(FileAsset).filter(FileAsset.id == job.file_id).first()
                if asset:
                    asset.status = "failed"
                    asset.error_message = str(exc)
                    asset.updated_at = datetime.utcnow()

                db.commit()

        finally:
            db.close()

    def _update(
        self,
        db: Session,
        job: IngestionJob,
        asset: FileAsset,
        status: str,
        progress: int,
        message: str,
    ) -> None:
        job.status = status
        job.progress = progress
        job.message = message
        job.updated_at = datetime.utcnow()

        asset.status = status
        asset.updated_at = datetime.utcnow()

        db.commit()

    def _process_asset(self, asset: FileAsset) -> list[RawChunk]:
        if asset.media_type == "text":
            return process_text_file(
                file_id=asset.id,
                path=asset.source_path,
                original_name=asset.original_name,
                media_type="text",
            )

        if asset.media_type == "pdf":
            return process_pdf_file(
                file_id=asset.id,
                path=asset.source_path,
                original_name=asset.original_name,
            )

        if asset.media_type == "image":
            return process_image_file(
                file_id=asset.id,
                path=asset.source_path,
                original_name=asset.original_name,
            )

        if asset.media_type == "audio":
            return process_audio_file(
                file_id=asset.id,
                path=asset.source_path,
                original_name=asset.original_name,
            )

        if asset.media_type == "video":
            return process_video_file(
                file_id=asset.id,
                path=asset.source_path,
                original_name=asset.original_name,
            )

        raise ValueError(f"Unsupported media type: {asset.media_type}")

    def _chunk_to_vector_record(self, chunk: RawChunk) -> VectorRecord:
        metadata = dict(chunk.metadata)

        metadata["source_url"] = relative_media_url(metadata.get("source_path", ""))
        metadata["thumbnail_url"] = relative_media_url(metadata.get("thumbnail_path", ""))
        metadata["segment_url"] = relative_media_url(metadata.get("segment_path", ""))
        metadata["content_path"] = chunk.content_path or ""

        document = chunk.document or ""

        if chunk.content_path and chunk.mime_type:
            document = self._enrich_multimodal_chunk(chunk)
            embedding = self.gemini.embed_text_and_file(
                text=document,
                path=chunk.content_path,
                mime_type=chunk.mime_type,
            )
        else:
            embedding = self.gemini.embed_text(document, mode="document")

        return VectorRecord(
            id=chunk.id,
            document=document,
            embedding=embedding,
            metadata=metadata,
        )

    def _enrich_multimodal_chunk(self, chunk: RawChunk) -> str:
        media_type = chunk.media_type

        try:
            if media_type == "image":
                caption = self.gemini.caption_image(chunk.content_path, chunk.mime_type)
                return caption or "Image file."

            if media_type == "pdf":
                caption = self.gemini.caption_image(chunk.content_path, chunk.mime_type)
                return caption or chunk.document

            if media_type == "audio":
                transcript = self.gemini.transcribe_audio(chunk.content_path, chunk.mime_type)
                return transcript or "Audio segment."

            if media_type == "video":
                summary = self.gemini.summarize_video_segment(chunk.content_path, chunk.mime_type)

                audio_path = chunk.metadata.get("audio_path")
                if audio_path and Path(audio_path).exists():
                    try:
                        transcript = self.gemini.transcribe_audio(audio_path, "audio/wav")
                        if transcript:
                            summary = f"{summary}\n\nAudio transcript:\n{transcript}"
                    except Exception:
                        pass

                return summary or "Video segment."

        except Exception:
            return chunk.document or f"{media_type} content."

        return chunk.document