from dataclasses import asdict
from pathlib import Path

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from custom_dataclass import DatabaseConfig, EmbeddedDocument, SearchResult
from vectorstore.basevectorstore import BaseVectorStore
from vectorstore.queries import (
    _DELETE_EMBEDDED_DOCUMENTS,
    _GET_BY_PATH,
    _INSERT_SQL,
    _SEARCH_SQL,
)


class PostgresVectorStore(BaseVectorStore):
    def __init__(self, config: DatabaseConfig):
        self._conn = psycopg.connect(
            host=config.host,
            port=config.port,
            dbname=config.database,
            user=config.user,
            password=config.password,
        )
        register_vector(self._conn)

    def insert_many(self, documents: list[EmbeddedDocument]):
        with self._conn.cursor() as cursor:
            cursor.executemany(_INSERT_SQL, [asdict(doc) for doc in documents])

        self._conn.commit()

    def delete_many(self, paths: list[Path]):
        with self._conn.cursor() as cursor:
            cursor.execute(
                _DELETE_EMBEDDED_DOCUMENTS,
                ([str(path) for path in paths],),
            )

        self._conn.commit()

    def delete_all(self):
        with self._conn.cursor() as cur:
            cur.execute("DELETE FROM indexed_symbols")

        self._conn.commit()

    def _row_to_document(self, row: dict) -> EmbeddedDocument:
        return EmbeddedDocument(
            symbol_id=row["symbol_id"],
            content_hash=row["content_hash"],
            symbol_type=row["symbol_type"],
            qualified_name=row["qualified_name"],
            file_path=row["file_path"],
            start_line=row["start_line"],
            end_line=row["end_line"],
            source_code=row["source_code"],
            embedding=row["embedding"],
            embedding_model=row["embedding_model"],
        )

    def search(self, query_embedding: list[float], top_k: str = 20):
        with self._conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                _SEARCH_SQL, (Vector(query_embedding), Vector(query_embedding), top_k)
            )
            rows = cursor.fetchall()

        results = [
            SearchResult(document=self._row_to_document(row), distance=row["distance"])
            for row in rows
        ]

        return results

    def get_by_path(self, file_path) -> list[EmbeddedDocument]:
        with self._conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(_GET_BY_PATH, file_path)
            rows = cursor.fetchall()

        results = [
            SearchResult(document=self._row_to_document(row), distance=row["distance"])
            for row in rows
        ]

        return results

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
