from pathlib import Path

import psycopg

from custom_dataclass import DatabaseConfig, IndexedFile
from indexedfiles.baseindexedfile import BaseIndexedFile
from indexedfiles.queries import (
    _BATCH_INSERT_INDEXED_FILES,
    _DELETE_REMOVED_INDEXED_FILES,
    _GET_ALL_INDEXED_FILES,
    _TRUNCATE_INDEXED_FILES,
)


class PostgresIndexedFile(BaseIndexedFile):
    PARSER_VERSION = "1.0.0"

    def __init__(self, config: DatabaseConfig):
        self._conn = psycopg.connect(
            host=config.host,
            port=config.port,
            dbname=config.database,
            user=config.user,
            password=config.password,
        )

    def get_all(self) -> list[IndexedFile]:
        with self._conn.cursor() as cursor:
            cursor.execute(
                _GET_ALL_INDEXED_FILES,
            )

            rows = cursor.fetchall()

        results = [IndexedFile(file_path=row[0], file_hash=row[1]) for row in rows]

        return results

    def upsert_many(self, files: list[IndexedFile]) -> None:
        records = [
            (
                str(file.file_path),
                file.file_hash,
                self.PARSER_VERSION,
            )
            for file in files
        ]

        with self._conn.cursor() as cursor:
            cursor.executemany(
                _BATCH_INSERT_INDEXED_FILES,
                records,
            )

        self._conn.commit()

    def delete_many(self, paths: list[Path]):
        with self._conn.cursor() as cursor:
            cursor.execute(
                _DELETE_REMOVED_INDEXED_FILES,
                ([str(path) for path in paths],),
            )

        self._conn.commit()

    def delete_all(self):
        with self._conn.cursor() as cursor:
            cursor.execute(_TRUNCATE_INDEXED_FILES)
