from custom_dataclass import IndexingResult
from embeddings.ollama_embedder import OllamaEmbedder
from indexedfiles.postgresindexedfile import PostgresIndexedFile
from ingestion.changedetector import ChangeDetector
from ingestion.loader import LoaderFiles
from ingestion.parser import Parser
from vectorstore.basevectorstore import BaseVectorStore


class Indexer:
    def __init__(
        self,
        loader: LoaderFiles,
        parser: Parser,
        embedder: OllamaEmbedder,
        vector_store: BaseVectorStore,
        indexed_file_repository: PostgresIndexedFile,
        change_detector: ChangeDetector,
    ):
        self._loader = loader
        self._parser = parser
        self._embedder = embedder
        self._vector_store = vector_store
        self._indexed_file_repository = indexed_file_repository
        self._change_detector = change_detector

    def index(self) -> IndexingResult:

        current_files = self._loader.load_files()

        indexed_files = self._indexed_file_repository.get_all()

        changes = self._change_detector.detect(
            current_files=current_files,
            indexed_files=indexed_files,
        )

        modified_paths = {file.file_path for file in changes.modified}

        files_to_delete = changes.deleted | modified_paths

        files_to_index = [
            *changes.added,
            *changes.modified,
        ]

        if not files_to_delete and not files_to_index:
            return IndexingResult(
                added_files=0,
                modified_files=0,
                deleted_files=0,
                indexed_files=0,
                indexed_symbols=0,
                up_to_date=True,
            )

        # Delete old vectors for deleted + modified files
        if files_to_delete:
            self._vector_store.delete_many(list(files_to_delete))

        # Remove deleted files from snapshot table
        if changes.deleted:
            self._indexed_file_repository.delete_many(list(changes.deleted))

        paths_to_index = [file.file_path for file in files_to_index]

        symbols = self._parser.parse_files(paths_to_index)

        embedded_documents = self._embedder.embed_symbols(symbols)

        self._vector_store.insert_many(embedded_documents)

        # Update snapshot ONLY after successful indexing
        if files_to_index:
            self._indexed_file_repository.upsert_many(files_to_index)

        return IndexingResult(
            added_files=len(changes.added),
            modified_files=len(changes.modified),
            deleted_files=len(changes.deleted),
            indexed_files=len(files_to_index),
            indexed_symbols=len(symbols),
            up_to_date=False,
        )
