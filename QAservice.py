from chatmodel.basechatmodel import BaseChatModel
from promptbuilder import PromptBuilder
from retriever import Retriever


class QAService:
    def __init__(
        self,
        retriever: Retriever,
        prompt_builder: PromptBuilder,
        chat_model: BaseChatModel,
        similarity_threshold: float = 0.55,
    ) -> None:

        self._retriever = retriever
        self._prompt_builder = prompt_builder
        self._chat_model = chat_model
        self._similarity_threshold = similarity_threshold

    def ask(
        self,
        question: str,
        top_k: int = 10,
    ) -> str:

        search_results = self._retriever.retrieve(
            question=question,
            top_k=top_k,
        )

        if search_results and search_results[0].distance > self._similarity_threshold:
            return "I couldn't find any relevant information in the indexed codebase."

        messages = self._prompt_builder.build(
            question=question,
            search_results=search_results,
        )

        response = self._chat_model.chat(messages)

        return response.content
