import hashlib
from abc import ABC, abstractmethod

from custom_dataclass import (
    Document,
    EmbeddedDocument,
    Symbol,
)


class BaseEmbedder(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str:
        """Name of the embedding model."""
        pass

    @abstractmethod
    def _embed(self, documents: list[Document]) -> list[list[float]]:
        """
        Provider-specific embedding implementation.
        """
        pass

    def _generate_symbol_key(self, symbol: Symbol) -> str:
        key = f"{symbol.symbol_type}:{symbol.file_path}:{symbol.qualified_name}"

        return hashlib.sha256(key.encode("utf-8")).hexdigest()

    def _generate_content_hash(self, symbol: Symbol) -> str:
        return hashlib.sha256(symbol.source.encode("utf-8")).hexdigest()

    def build_document(self, symbol: Symbol) -> Document:

        text = f"""Type: {symbol.symbol_type}
Qualified Name: {symbol.qualified_name}
File: {symbol.file_path}

Code:
{symbol.source}
"""

        metadata = {
            "symbol_type": symbol.symbol_type,
            "qualified_name": symbol.qualified_name,
            "file_path": symbol.file_path,
            "start_line": symbol.start_line,
            "end_line": symbol.end_line,
        }

        return Document(
            text=text,
            metadata=metadata,
        )

    def build_documents(self, symbols: list[Symbol]) -> list[Document]:

        return [self.build_document(symbol) for symbol in symbols]

    def _build_embedded_document(
        self,
        symbol: Symbol,
        document: Document,
        embedding: list[float],
    ) -> EmbeddedDocument:

        return EmbeddedDocument(
            symbol_id=self._generate_symbol_key(symbol),
            content_hash=self._generate_content_hash(symbol),
            symbol_type=symbol.symbol_type,
            qualified_name=symbol.qualified_name,
            file_path=symbol.file_path,
            start_line=symbol.start_line,
            end_line=symbol.end_line,
            source_code=document.text,
            embedding=embedding,
            embedding_model=self.model_name,
        )

    def embed_symbols(self, symbols: list[Symbol]) -> list[EmbeddedDocument]:
        """
        Public API of the embedder.
        """

        documents = self.build_documents(symbols)

        embeddings = self._embed(documents)

        return [
            self._build_embedded_document(
                symbol,
                document,
                embedding,
            )
            for symbol, document, embedding in zip(
                symbols,
                documents,
                embeddings,
            )
        ]
