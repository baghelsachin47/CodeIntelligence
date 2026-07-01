from abc import ABC, abstractmethod
from pathlib import Path

from custom_dataclass import IndexedFile


class BaseIndexedFile(ABC):
    @abstractmethod
    def get_all(self) -> list[IndexedFile]: ...

    def upsert_many(self, files: list[IndexedFile]) -> None: ...

    def delete_many(self, paths: list[Path]): ...

    def delete_all(self): ...
