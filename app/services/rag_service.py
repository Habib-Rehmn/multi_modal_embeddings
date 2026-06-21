from app.config import settings
from app.services.search_service import SearchService
from app.services.gemini_service import GeminiService


class RagService:
    def __init__(self):
        self.search_service = SearchService()
        self.gemini = GeminiService()

    def answer(self, question: str, top_k: int | None = None, media_type: str | None = None) -> dict:
        results = self.search_service.search_text(
            query=question,
            media_type=media_type,
            top_k=top_k or settings.top_k_default,
        )

        context_blocks = []

        for index, result in enumerate(results, start=1):
            meta = result["metadata"]

            source_line = (
                f"Source {index}: "
                f"file={meta.get('file_name', '')}, "
                f"media_type={meta.get('media_type', '')}, "
                f"chunk_type={meta.get('chunk_type', '')}, "
                f"page={meta.get('page_number', '')}, "
                f"start_seconds={meta.get('start_seconds', '')}, "
                f"end_seconds={meta.get('end_seconds', '')}"
            )

            context_blocks.append(
                f"{source_line}\nContent:\n{result['document']}\n"
            )

        context = "\n---\n".join(context_blocks)

        system_instruction = (
            "You are a multimodal RAG assistant. "
            "Answer only from the retrieved evidence. "
            "If the evidence is weak or incomplete, say so clearly. "
            "Mention relevant file names, pages, or timestamps when available."
        )

        prompt = f"""
User question:
{question}

Retrieved evidence:
{context}

Write a helpful answer. Use the evidence. Do not invent facts.
"""

        answer = self.gemini.generate_text(
            contents=prompt,
            system_instruction=system_instruction,
            temperature=0.2,
        )

        return {
            "answer": answer,
            "sources": results,
        }