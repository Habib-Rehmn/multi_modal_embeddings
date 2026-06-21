from pathlib import Path

from app.config import settings
from app.services.chroma_service import ChromaService
from app.services.gemini_service import GeminiService
from app.utils.file_utils import guess_mime_type


class SearchService:
    def __init__(self):
        self.gemini = GeminiService()
        self.chroma = ChromaService()

    def _filter_by_relevance(self, results: list[dict]) -> list[dict]:
        return [
            result
            for result in results
            if float(result.get("score") or 0) >= settings.min_relevance_score
        ]

    def search_text(
        self,
        query: str,
        media_type: str | None = None,
        top_k: int | None = None,
    ) -> list[dict]:
        embedding = self.gemini.embed_text(query, mode="query")

        where = None
        if media_type and media_type != "all":
            where = {"media_type": media_type}

        results = self.chroma.query(
            query_embedding=embedding,
            top_k=top_k or settings.top_k_default,
            where=where,
        )

        return self._filter_by_relevance(results)

    def search_file(
        self,
        file_path: str,
        mime_type: str | None = None,
        media_type: str | None = None,
        top_k: int | None = None,
    ) -> list[dict]:
        mime_type = mime_type or guess_mime_type(file_path)

        embedding = self.gemini.embed_file(
            path=file_path,
            mime_type=mime_type,
        )

        where = None
        if media_type and media_type != "all":
            where = {"media_type": media_type}

        results = self.chroma.query(
            query_embedding=embedding,
            top_k=top_k or settings.top_k_default,
            where=where,
        )

        return self._filter_by_relevance(results)
