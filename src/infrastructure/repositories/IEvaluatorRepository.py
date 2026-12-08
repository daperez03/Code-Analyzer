
from domain.entities.File import File
from abc import ABC, abstractmethod

class IEvaluatorRepository(ABC):
    @abstractmethod
    async def evaluate(self, file: File) -> tuple[File, str]:
        raise NotImplementedError(
            "This method should be implemented in subclasses.")