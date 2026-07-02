from custom_dataclass import IndexingResult
from indexer import Indexer
from QAservice import QAService


class CodeIntelligenceApp:
    def __init__(self, indexer: Indexer, qa_service: QAService):
        self._indexer = indexer
        self._qa_service = qa_service

    def index(self) -> IndexingResult:
        return self._indexer.index()

    def ask(self, question: str) -> str:
        return self._qa_service.ask(question=question)
