from abc import ABC, abstractmethod
from domain.entities import Dataset

class IEvaluationService(ABC):

    @abstractmethod
    def evaluate(self, dataset: Dataset) -> Dataset:
        pass