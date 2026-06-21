import mimetypes
import re
import uuid
from pathlib import Path

from PIL import Image, ImageOps


TEXT_EXTENSIONS = {
    ".csv",
    ".html",
    ".json",
    ".log",
    ".md",
    ".rst",
    ".text",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex}"


def safe_filename(filename: str) -> str:
    name = Path(filename or "upload").name.strip()
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    name = name.strip("._")
    return name or "upload"


def guess_mime_type(path: str | Path) -> str:
    mime_type, _ = mimetypes.guess_type(str(path))
    return mime_type or "application/octet-stream"


def detect_media_type(filename: str, mime_type: str | None = None) -> str:
    suffix = Path(filename).suffix.lower()
    mime_type = (mime_type or guess_mime_type(filename)).lower()

    if mime_type == "application/pdf" or suffix == ".pdf":
        return "pdf"

    if mime_type.startswith("image/"):
        return "image"

    if mime_type.startswith("audio/"):
        return "audio"

    if mime_type.startswith("video/"):
        return "video"

    if mime_type.startswith("text/") or suffix in TEXT_EXTENSIONS:
        return "text"

    return "unknown"


def relative_media_url(path: str | Path | None) -> str:
    if not path:
        return ""

    raw_path = Path(path)
    normalized = raw_path.as_posix().lstrip("./")

    if normalized.startswith("data/"):
        return f"/media/{normalized.removeprefix('data/')}"

    try:
        relative = raw_path.resolve().relative_to(Path("data").resolve())
    except (OSError, ValueError):
        return ""

    return f"/media/{relative.as_posix()}"


def create_image_thumbnail(
    source_path: str | Path,
    output_path: str | Path,
    size: tuple[int, int] = (480, 480),
) -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source_path) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail(size)

        if image.mode not in {"RGB", "L"}:
            image = image.convert("RGB")

        image.save(output, quality=85, optimize=True)

    return str(output)
