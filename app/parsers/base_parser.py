from abc import ABC, abstractmethod
from app.models.code_node import CodeNode

class BaseCodeParser(ABC):
    @abstractmethod
    def parse(self, filepath: str, content: str) -> CodeNode:
        pass
