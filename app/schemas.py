from dataclasses import dataclass, field
from typing import Any


@dataclass
class RawChunk:
    id: str
    media_type: str
    chunk_type: str
    document: str
    metadata: dict[str, Any] = field(default_factory=dict)

    # For direct multimodal embedding
    content_path: str | None = None
    mime_type: str | None = None


@dataclass
class VectorRecord:
    id: str
    document: str
    embedding: list[float]
    metadata: dict[str, Any]