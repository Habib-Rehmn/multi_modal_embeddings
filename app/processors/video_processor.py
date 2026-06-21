from pathlib import Path

from app.config import settings
from app.schemas import RawChunk
from app.utils.ffmpeg_utils import (
    extract_audio_from_video,
    extract_video_thumbnail,
    split_video,
)


def process_video_file(file_id: str, path: str, original_name: str) -> list[RawChunk]:
    source = Path(path)
    out_dir = settings.processed_dir / file_id / "video_segments"

    segments = split_video(
        input_path=source,
        output_dir=out_dir,
        segment_seconds=settings.video_segment_seconds,
    )

    raw_chunks = []

    for index, segment in enumerate(segments):
        segment_path = Path(segment["path"])

        thumbnail_path = settings.thumbnail_dir / f"{file_id}_video_{index:04d}.jpg"
        extract_video_thumbnail(
            video_path=segment_path,
            output_path=thumbnail_path,
            at_seconds=1,
        )

        audio_path = settings.processed_dir / file_id / "video_audio" / f"{segment_path.stem}.wav"

        try:
            extract_audio_from_video(segment_path, audio_path)
            audio_path_str = str(audio_path)
        except Exception:
            audio_path_str = ""

        raw_chunks.append(
            RawChunk(
                id=f"{file_id}_video_{index:04d}",
                media_type="video",
                chunk_type="video_segment",
                document="Video segment pending visual summary.",
                content_path=str(segment_path),
                mime_type="video/mp4",
                metadata={
                    "file_id": file_id,
                    "file_name": original_name,
                    "media_type": "video",
                    "chunk_type": "video_segment",
                    "chunk_index": index,
                    "source_path": path,
                    "segment_path": str(segment_path),
                    "thumbnail_path": str(thumbnail_path),
                    "audio_path": audio_path_str,
                    "start_seconds": segment["start_seconds"],
                    "end_seconds": segment["end_seconds"],
                },
            )
        )

    return raw_chunks