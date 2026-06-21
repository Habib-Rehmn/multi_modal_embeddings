import chromadb

from app.config import settings
from app.schemas import VectorRecord
from app.utils.chroma_utils import sanitize_metadata


class ChromaService:
    def __init__(self):
        self.client = chromadb.HttpClient(
            host=settings.chroma_host,
            port=settings.chroma_port,
        )

        self.collection = self.client.get_or_create_collection(
            name=settings.chroma_collection,
            metadata={"hnsw:space": "cosine"},
        )

    def count(self) -> int:
        return self.collection.count()

    def add_records(self, records: list[VectorRecord]) -> None:
        if not records:
            return

        self.collection.add(
            ids=[r.id for r in records],
            embeddings=[r.embedding for r in records],
            documents=[r.document or "" for r in records],
            metadatas=[sanitize_metadata(r.metadata) for r in records],
        )

    def query(
        self,
        query_embedding: list[float],
        top_k: int = 8,
        where: dict | None = None,
        where_document: dict | None = None,
    ) -> list[dict]:
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            where_document=where_document,
            include=["documents", "metadatas", "distances"],
        )

        items = []

        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        for item_id, doc, meta, distance in zip(ids, docs, metas, distances):
            items.append(
                {
                    "id": item_id,
                    "document": doc,
                    "metadata": meta,
                    "distance": distance,
                    "score": max(0, 1 - float(distance)),
                }
            )

        return items

    def get_by_file_id(self, file_id: str) -> dict:
        return self.collection.get(
            where={"file_id": file_id},
            include=["documents", "metadatas"],
        )

    def delete_by_file_id(self, file_id: str) -> None:
        self.collection.delete(
            where={"file_id": file_id}
        )