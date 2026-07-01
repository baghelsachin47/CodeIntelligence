from typing import TypeVar

from ollama import Client

from custom_dataclass import Document
from embeddings.base import BaseEmbedder

T = TypeVar("T")


class OllamaEmbedder(BaseEmbedder):
    def __init__(
        self,
        model: str = "nomic-embed-text-v2-moe:latest",
        host: str = "http://localhost:11434",
        batch_size: int = 100,
    ):

        self._model = model
        self.batch_size = batch_size

        self.client = Client(host=host)

    @property
    def model_name(self) -> str:
        return self._model

    @staticmethod
    def _chunk_documents(items: list[T], batch_size: int) -> list[list[T]]:

        return [
            items[start : start + batch_size]
            for start in range(
                0,
                len(items),
                batch_size,
            )
        ]

    def _embed(self, documents: list[Document]) -> list[list[float]]:

        all_embeddings = []

        batches = self._chunk_documents(
            documents,
            self.batch_size,
        )

        for batch in batches:
            response = self.client.embed(
                model=self._model,
                input=[document.text for document in batch],
            )

            embeddings = response.get("embeddings")

            if embeddings is None:
                raise RuntimeError("Failed to generate embeddings.")

            all_embeddings.extend(embeddings)

        return all_embeddings

    def embed_text(self, text: str) -> list[float]:
        return self.client.embed(model=self.model_name, input=text)["embeddings"][0]
