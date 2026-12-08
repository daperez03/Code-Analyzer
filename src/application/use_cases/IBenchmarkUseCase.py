from abc import ABC, abstractmethod
from typing import List

class IBenchmarkUseCase(ABC):

    @abstractmethod
    async def execute(
        self, 
        id_prefix: str,
        runs: range | int,
        dataset: str,
        model: str,
        user_prompt: str,
        system_prompt: str,
        json_schema: str,
        parameters: dict,
        save_path: str,
    ) -> dict:
        raise NotImplementedError(
            "This method should be implemented in subclasses.")