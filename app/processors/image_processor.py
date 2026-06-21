from pathlib import Path

from app.config import settings
from app.schemas import RawChunk
from app.utils.file_utils import create_image_thumbnail, guess_mime_type


def process_image_file(file_id: str, path: str, original_name: str) -> list[RawChunk]:
    source = Path(path)
    thumb_path = settings.thumbnail_dir / f"{file_id}.jpg"

    create_image_thumbnail(source, thumb_path)

    return [
        RawChunk(
            id=f"{file_id}_image_0000",
            media_type="image",
            chunk_type="image",
            document="Image file pending caption.",
            content_path=str(source),
            mime_type=guess_mime_type(source),
            metadata={
                "file_id": file_id,
                "file_name": original_name,
                "media_type": "image",
                "chunk_type": "image",
                "chunk_index": 0,
                "source_path": str(source),
                "thumbnail_path": str(thumb_path),
            },
        )
    ]