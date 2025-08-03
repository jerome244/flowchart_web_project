from abc import ABC, abstractmethod

class AbstractStore(ABC):
    @abstractmethod
    def get_graph(self, zip_hash):
        pass

    @abstractmethod
    def save_graph(self, zip_hash, graph):
        pass

    @abstractmethod
    def get_code(self, zip_hash):
        pass

    @abstractmethod
    def save_code(self, zip_hash, file_map):
        pass
