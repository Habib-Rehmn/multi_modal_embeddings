import json
import math
import subprocess
from pathlib import Path


def run_cmd(cmd: list[str]) -> None:
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)


def get_duration_seconds(path: str | Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(path),
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    data = json.loads(result.stdout)
    return float(data["format"]["duration"])


def split_audio(input_path: str | Path, output_dir: str | Path, segment_seconds: int) -> list[dict]:
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    duration = get_duration_seconds(input_path)
    segments = []

    total = math.ceil(duration / segment_seconds)

    for index in range(total):
        start = index * segment_seconds
        length = min(segment_seconds, duration - start)
        out_path = output_dir / f"{input_path.stem}_audio_{index:04d}.wav"

        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            str(start),
            "-t",
            str(length),
            "-i",
            str(input_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(out_path),
        ]
        run_cmd(cmd)

        segments.append(
            {
                "path": str(out_path),
                "start_seconds": int(start),
                "end_seconds": int(start + length),
            }
        )

    return segments


def split_video(input_path: str | Path, output_dir: str | Path, segment_seconds: int) -> list[dict]:
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    duration = get_duration_seconds(input_path)
    total = math.ceil(duration / segment_seconds)

    segments = []

    for index in range(total):
        start = index * segment_seconds
        length = min(segment_seconds, duration - start)
        out_path = output_dir / f"{input_path.stem}_video_{index:04d}.mp4"

        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            str(start),
            "-t",
            str(length),
            "-i",
            str(input_path),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(out_path),
        ]
        run_cmd(cmd)

        segments.append(
            {
                "path": str(out_path),
                "start_seconds": int(start),
                "end_seconds": int(start + length),
            }
        )

    return segments


def extract_video_thumbnail(video_path: str | Path, output_path: str | Path, at_seconds: int = 1) -> str:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        str(at_seconds),
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        "-q:v",
        "3",
        str(output_path),
    ]
    run_cmd(cmd)

    return str(output_path)


def extract_audio_from_video(video_path: str | Path, output_path: str | Path) -> str:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        str(output_path),
    ]
    run_cmd(cmd)

    return str(output_path)