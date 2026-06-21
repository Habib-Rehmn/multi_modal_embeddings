from pathlib import Path

from app.config import settings
from app.schemas import RawChunk


def split_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    chunk_size = chunk_size or settings.text_chunk_size
    overlap = overlap if overlap is not None else settings.text_chunk_overlap

    text = " ".join(text.split())
    if not text:
        return []

    chunks: list[str] = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(0, end - overlap)
        start = next_start if next_start > start else end

    return chunks


def process_text_file(
    file_id: str,
    path: str,
    original_name: str,
    media_type: str = "text",
) -> list[RawChunk]:
    source = Path(path)
    text = source.read_text(encoding="utf-8", errors="ignore")
    chunks = split_text(text)

    return [
        RawChunk(
            id=f"{file_id}_text_{index:04d}",
            media_type=media_type,
            chunk_type="text_chunk",
            document=chunk,
            metadata={
                "file_id": file_id,
                "file_name": original_name,
                "media_type": media_type,
                "chunk_type": "text_chunk",
                "chunk_index": index,
                "source_path": str(source),
            },
        )
        for index, chunk in enumerate(chunks)
    ]
