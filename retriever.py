from custom_dataclass import SearchResult
from embeddings.base import BaseEmbedder
from vectorstore.basevectorstore import BaseVectorStore


class Retriever:
    def __init__(
        self,
        embedder: BaseEmbedder,
        vector_store: BaseVectorStore,
    ) -> None:
        self._embedder = embedder
        self._vector_store = vector_store

    def retrieve(
        self,
        question: str,
        top_k: int = 20,
    ) -> list[SearchResult]:

        query_embedding = self._embedder.embed_text(question)

        return self._vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
        )
