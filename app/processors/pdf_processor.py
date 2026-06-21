from pathlib import Path

import fitz

from app.config import settings
from app.processors.text_processor import split_text
from app.schemas import RawChunk


def render_pdf_page(page, output_path: Path) -> str:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
    pix.save(output_path)

    return str(output_path)


def process_pdf_file(file_id: str, path: str, original_name: str) -> list[RawChunk]:
    doc = fitz.open(path)
    raw_chunks: list[RawChunk] = []

    for page_index in range(len(doc)):
        page = doc[page_index]
        page_number = page_index + 1

        page_image_path = settings.processed_dir / file_id / f"page_{page_number:04d}.png"
        render_pdf_page(page, page_image_path)

        thumbnail_path = settings.thumbnail_dir / f"{file_id}_page_{page_number:04d}.png"
        render_pdf_page(page, thumbnail_path)

        text = page.get_text("text").strip()

        if text:
            chunks = split_text(text)

            for chunk_index, chunk in enumerate(chunks):
                raw_chunks.append(
                    RawChunk(
                        id=f"{file_id}_pdf_p{page_number:04d}_text_{chunk_index:04d}",
                        media_type="pdf",
                        chunk_type="pdf_text_chunk",
                        document=chunk,
                        metadata={
                            "file_id": file_id,
                            "file_name": original_name,
                            "media_type": "pdf",
                            "chunk_type": "pdf_text_chunk",
                            "page_number": page_number,
                            "chunk_index": chunk_index,
                            "source_path": path,
                            "thumbnail_path": str(thumbnail_path),
                        },
                    )
                )

        # Visual page embedding is useful for scanned PDFs, diagrams, layouts, charts.
        raw_chunks.append(
            RawChunk(
                id=f"{file_id}_pdf_p{page_number:04d}_visual",
                media_type="pdf",
                chunk_type="pdf_page_visual",
                document=f"Visual representation of PDF page {page_number}.",
                content_path=str(page_image_path),
                mime_type="image/png",
                metadata={
                    "file_id": file_id,
                    "file_name": original_name,
                    "media_type": "pdf",
                    "chunk_type": "pdf_page_visual",
                    "page_number": page_number,
                    "chunk_index": 0,
                    "source_path": path,
                    "thumbnail_path": str(thumbnail_path),
                },
            )
        )

    return raw_chunks