import os

from dotenv import load_dotenv

from chatmodel.ollamachatmodel import OllamaChatModel
from codeintelligence import CodeIntelligenceApp
from custom_dataclass import DatabaseConfig
from embeddings.ollama_embedder import OllamaEmbedder
from indexedfiles.postgresindexedfile import PostgresIndexedFile
from indexer import Indexer
from ingestion.changedetector import ChangeDetector
from ingestion.loader import LoaderFiles
from ingestion.parser import PyParser
from promptbuilder import PromptBuilder
from QAservice import QAService
from retriever import Retriever
from ui.app import GradioUI
from vectorstore.postgresvectorstore import PostgresVectorStore

load_dotenv()

database_config = DatabaseConfig(
    host=os.getenv("POSTGRES_HOST"),
    port=os.getenv("POSTGRES_PORT"),
    database=os.getenv("POSTGRES_DB"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
)

indexer = Indexer(
    loader=LoaderFiles("D:\\DEV"),
    parser=PyParser(),
    embedder=OllamaEmbedder(),
    vector_store=PostgresVectorStore(database_config),
    indexed_file_repository=PostgresIndexedFile(database_config),
    change_detector=ChangeDetector(),
)

retriever = Retriever(
    embedder=OllamaEmbedder(), vector_store=PostgresVectorStore(database_config)
)

prompt_builder = PromptBuilder()

chat_model = OllamaChatModel(model_name="gemma4:latest")

qa_service = QAService(
    retriever=retriever,
    prompt_builder=prompt_builder,
    chat_model=chat_model,
    similarity_threshold=0.75,
)

application = CodeIntelligenceApp(indexer=indexer, qa_service=qa_service)

ui = GradioUI(application)

demo = ui.build()

demo.launch()
