from dataclasses import dataclass
from enum import Enum
from pathlib import Path


@dataclass
class Symbol:
    symbol_type: str
    name: str
    qualified_name: str
    file_path: str
    start_line: int
    end_line: int
    source: str


@dataclass
class Document:
    text: str
    metadata: dict


@dataclass
class EmbeddedDocument:
    symbol_id: str
    content_hash: str
    symbol_type: str
    qualified_name: str
    file_path: str
    start_line: int
    end_line: int
    source_code: str
    embedding: list[float]
    embedding_model: str


@dataclass
class SearchResult:
    document: EmbeddedDocument
    distance: float


@dataclass
class DatabaseConfig:
    host: str
    port: int
    database: str
    user: str
    password: str


@dataclass
class ChatMessage:
    role: str
    content: str


class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass(slots=True, frozen=True)
class IndexedFile:
    file_path: Path
    file_hash: Path


@dataclass(slots=True)
class IndexChanges:
    added: list[IndexedFile]
    modified: list[IndexedFile]
    deleted: list[Path]

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.modified or self.deleted)


@dataclass(slots=True)
class IndexingResult:
    indexed_files: int
    indexed_symbols: int
    added_files: int
    modified_files: int
    deleted_files: int
    up_to_date: float
