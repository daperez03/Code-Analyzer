from abc import ABC, abstractmethod

class ILLMRepository(ABC):
    
    @abstractmethod
    async def create_message(
            self, 
            model: str,
            user_prompt: str, 
            system_prompt: str = None,
            json_schema: dict = None,
            parameters: dict = None) -> str:
        raise NotImplementedError(
            "This method should be implemented in subclasses.")