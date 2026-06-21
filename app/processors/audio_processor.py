from pathlib import Path

from app.config import settings
from app.schemas import RawChunk
from app.utils.ffmpeg_utils import split_audio


def process_audio_file(file_id: str, path: str, original_name: str) -> list[RawChunk]:
    source = Path(path)
    out_dir = settings.processed_dir / file_id / "audio_segments"

    segments = split_audio(
        input_path=source,
        output_dir=out_dir,
        segment_seconds=settings.audio_segment_seconds,
    )

    raw_chunks = []

    for index, segment in enumerate(segments):
        raw_chunks.append(
            RawChunk(
                id=f"{file_id}_audio_{index:04d}",
                media_type="audio",
                chunk_type="audio_segment",
                document="Audio segment pending transcript.",
                content_path=segment["path"],
                mime_type="audio/wav",
                metadata={
                    "file_id": file_id,
                    "file_name": original_name,
                    "media_type": "audio",
                    "chunk_type": "audio_segment",
                    "chunk_index": index,
                    "source_path": path,
                    "segment_path": segment["path"],
                    "start_seconds": segment["start_seconds"],
                    "end_seconds": segment["end_seconds"],
                },
            )
        )

    return raw_chunks