from abc import ABC, abstractmethod

from custom_dataclass import ChatMessage


class BaseChatModel(ABC):
    @abstractmethod
    def chat(
        self,
        messages: list[ChatMessage],
    ) -> ChatMessage:
        """
        Generate a response for the given conversation.
        """
        pass
