from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Text

from app.db.database import Base


class FileAsset(Base):
    __tablename__ = "file_assets"

    id = Column(String, primary_key=True, index=True)
    original_name = Column(String, nullable=False)
    stored_name = Column(String, nullable=False)
    mime_type = Column(String, nullable=False)
    media_type = Column(String, nullable=False)

    source_path = Column(String, nullable=False)
    size_bytes = Column(Integer, default=0)

    status = Column(String, default="uploaded")  # uploaded, processing, indexed, failed, deleted
    total_chunks = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id = Column(String, primary_key=True, index=True)
    file_id = Column(String, index=True, nullable=False)

    status = Column(String, default="queued")  # queued, processing, completed, failed
    progress = Column(Integer, default=0)
    message = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)