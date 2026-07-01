from abc import ABC, abstractmethod

from custom_dataclass import EmbeddedDocument


class BaseVectorStore(ABC):
    @abstractmethod
    def insert_many(self, documents: list[EmbeddedDocument]):
        pass

    @abstractmethod
    def search(self, query_embedding: list[float], top_k: int):
        pass

    @abstractmethod
    def delete_many(self, symbol_ids: list[str]):
        pass

    # @abstractmethod
    # def update(self, document: EmbeddedDocument):
    #     pass

    @abstractmethod
    def get_by_path(self, file_path: str) -> list[EmbeddedDocument]:
        pass
