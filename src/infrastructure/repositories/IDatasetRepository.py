from abc import ABC, abstractmethod
from domain.entities import Dataset


class IDatasetRepository(ABC):

    @abstractmethod
    def read_dataset(self, dataset_name: str) -> Dataset:
        raise NotImplementedError(
            "This method should be implemented in subclasses.")
