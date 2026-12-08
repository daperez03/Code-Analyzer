from abc import ABC, abstractmethod

class IBenchmarkRepository(ABC):
    
    @abstractmethod
    async def execute(
        self, 
        id_prefix: str,
        dataset: str,
        runs: int,
        model: str,
        user_prompt: str,
        system_prompt: str,
        json_schema: str,
        parameters: dict,
        save_path: str,
    ) -> dict:
        raise NotImplementedError(
            "This method should be implemented in subclasses.")