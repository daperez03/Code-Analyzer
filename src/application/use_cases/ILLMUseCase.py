from abc import ABC, abstractmethod

class ILLMUseCase(ABC):
    @abstractmethod
    async def create_message(
        self, 
        model: str, 
        user_prompt: str, 
        system_prompt: str = None, 
        json_schema: str = None,
        parameters: dict = None) -> str:
        raise NotImplementedError(
            "This method should be implemented in subclasses.")