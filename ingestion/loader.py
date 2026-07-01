from pathlib import Path


class LoaderFiles:
    SUPPORTED_EXTENSIONS = {".py"}
    IGNORE_FOLDERS = {
        "node_modules",
        ".git",
        "venv",
        ".venv",
        "__pycache__",
        "dist",
        "build",
    }

    def __init__(self, root_dir: str):
        self.root_dir = root_dir

    def load_files(self):
        files = []

        for path in Path(self.root_dir).rglob("*"):
            if path.suffix in self.SUPPORTED_EXTENSIONS and not any(
                folder in path.parts for folder in self.IGNORE_FOLDERS
            ):
                files.append(path)

        return files
