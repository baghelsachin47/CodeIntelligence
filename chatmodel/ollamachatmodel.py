from ollama import Client

from chatmodel.basechatmodel import BaseChatModel
from custom_dataclass import ChatMessage, MessageRole


class OllamaChatModel(BaseChatModel):
    def __init__(
        self,
        model_name: str = "codeqwen:latest",
        host: str | None = None,
    ):
        self._model_name = model_name
        self._client = Client(host=host) if host else Client()

    def chat(self, messages: list[ChatMessage]) -> ChatMessage:
        response = self._client.chat(
            model=self._model_name, messages=self._to_ollama_messages(messages)
        )

        return ChatMessage(
            role=MessageRole.ASSISTANT, content=response["message"]["content"]
        )

    @staticmethod
    def _to_ollama_messages(messages: list[ChatMessage]) -> list[dict]:
        return [
            {"role": message.role.value, "content": message.content}
            for message in messages
        ]
