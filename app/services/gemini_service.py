from pathlib import Path

from google import genai
from google.genai import types

from app.config import settings


class GeminiService:
    def __init__(self):
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def _embed_config(self):
        return types.EmbedContentConfig(
            output_dimensionality=settings.embedding_dim
        )

    def _file_part(self, path: str | Path, mime_type: str):
        with open(path, "rb") as f:
            data = f.read()

        return types.Part.from_bytes(
            data=data,
            mime_type=mime_type,
        )

    def embed_text(self, text: str, mode: str = "document") -> list[float]:
        """
        Gemini Embedding 2 does not use task_type.
        For text-only retrieval, use task instructions inside the prompt.
        """
        text = text.strip()

        if mode == "query":
            content = f"task: retrieval query\nquery: {text}"
        else:
            content = f"task: retrieval document\ncontent: {text}"

        result = self.client.models.embed_content(
            model=settings.gemini_embed_model,
            contents=content,
            config=self._embed_config(),
        )

        return list(result.embeddings[0].values)

    def embed_file(self, path: str | Path, mime_type: str) -> list[float]:
        result = self.client.models.embed_content(
            model=settings.gemini_embed_model,
            contents=[self._file_part(path, mime_type)],
            config=self._embed_config(),
        )

        return list(result.embeddings[0].values)

    def embed_text_and_file(self, text: str, path: str | Path, mime_type: str) -> list[float]:
        """
        Aggregated multimodal embedding:
        text + image/audio/video/PDF part becomes one embedding.
        """
        parts = [
            text.strip(),
            self._file_part(path, mime_type),
        ]

        result = self.client.models.embed_content(
            model=settings.gemini_embed_model,
            contents=parts,
            config=self._embed_config(),
        )

        return list(result.embeddings[0].values)

    def generate_text(self, contents, system_instruction: str | None = None, temperature: float = 0.2) -> str:
        config = types.GenerateContentConfig(
            temperature=temperature,
            system_instruction=system_instruction,
        )

        response = self.client.models.generate_content(
            model=settings.gemini_llm_model,
            contents=contents,
            config=config,
        )

        return response.text or ""

    def caption_image(self, path: str | Path, mime_type: str) -> str:
        prompt = (
            "Create a concise retrieval caption for this image. "
            "Mention visible objects, scene, text if any, and useful search keywords. "
            "Do not invent hidden details."
        )

        return self.generate_text(
            contents=[prompt, self._file_part(path, mime_type)],
            temperature=0.1,
        ).strip()

    def transcribe_audio(self, path: str | Path, mime_type: str) -> str:
        prompt = (
            "Transcribe this audio as accurately as possible. "
            "If speech is unclear, provide a short description of the audio."
        )

        return self.generate_text(
            contents=[prompt, self._file_part(path, mime_type)],
            temperature=0.1,
        ).strip()

    def summarize_video_segment(self, path: str | Path, mime_type: str) -> str:
        prompt = (
            "Describe this video segment for retrieval. "
            "Mention important visible actions, objects, scene, and any readable text. "
            "Be concise and factual."
        )

        return self.generate_text(
            contents=[prompt, self._file_part(path, mime_type)],
            temperature=0.1,
        ).strip()