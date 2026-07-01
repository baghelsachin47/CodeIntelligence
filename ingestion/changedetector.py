import hashlib
from pathlib import Path

from custom_dataclass import IndexChanges, IndexedFile


class ChangeDetector:
    """
    Compares the current filesystem snapshot with the previously indexed
    snapshot and identifies added, modified, and deleted files.
    """

    def detect(
        self, current_files: list[Path], indexed_files: list[IndexedFile]
    ) -> IndexChanges:

        current_snapshot = self._build_current_snapshot(file_paths=current_files)

        previous_snapshot: dict[Path, IndexedFile] = self._build_previous_snapshot(
            indexed_files=indexed_files
        )

        index_changes = self._compare(
            current_snapshot=current_snapshot, previous_snapshot=previous_snapshot
        )

        return index_changes

    def _build_previous_snapshot(
        self,
        indexed_files: list[IndexedFile],
    ) -> dict[Path, IndexedFile]:

        previous_snapshot = {}
        for file in indexed_files:
            previous_snapshot[Path(file.file_path)] = file

        return previous_snapshot

    def _build_current_snapshot(
        self, file_paths: list[Path]
    ) -> dict[Path, IndexedFile]:
        current_snapshot: dict[Path, IndexedFile] = {}

        for path in file_paths:
            file_hash = self._calculate_file_hash(path=path)
            current_snapshot[path] = IndexedFile(file_path=path, file_hash=file_hash)

        return current_snapshot

    def _calculate_file_hash(self, path: Path) -> str:
        hasher = hashlib.sha256()
        with path.open("rb") as file:
            while chunk := file.read(8192):
                hasher.update(chunk)

        return hasher.hexdigest()

    def _compare(
        self,
        current_snapshot: dict[Path, IndexedFile],
        previous_snapshot: dict[Path, IndexedFile],
    ) -> IndexChanges:

        current_paths = current_snapshot.keys()
        previous_paths = previous_snapshot.keys()

        count = 0

        for i in previous_snapshot:
            if i not in current_snapshot:
                count += 1

        added_files = [
            current_snapshot[path] for path in current_paths - previous_paths
        ]

        deleted_files = previous_paths - current_paths

        common_files = previous_paths & current_paths

        modified_files = []

        for path in common_files:
            if current_snapshot[path].file_hash != previous_snapshot[path].file_hash:
                modified_files.append(current_snapshot[path])

        return IndexChanges(
            added=added_files,
            deleted=deleted_files,
            modified=modified_files,
        )
