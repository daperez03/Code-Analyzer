from infrastructure.repositories import ILLMRepository
from domain.constants import HUGGINGFACE_MODELS_PROVIDERS
from huggingface_hub import AsyncInferenceClient
import logging
import os

class HuggingFaceLLMRepository(ILLMRepository):
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def create_message(
        self, 
        model: str,
        user_prompt: str, 
        system_prompt: str = None,
        json_schema: dict = None,
        parameters: dict = {}) -> str:
        messages = [
            {"role": "system", "content": system_prompt if system_prompt else ""},
            {"role": "user", "content": user_prompt}
        ]
        response_format = None
        if json_schema:
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": "code_evaluator",
                    "strict": True,
                    "schema": json_schema
                }
            }
        chunks: list[str] = []

        self.logger.info(f"Creating message with model {model}\n")
        self.logger.info(f"Parameters: \n{parameters}")
        if system_prompt:
            self.logger.info(f"System prompt: \n{system_prompt}")
        if json_schema:
            self.logger.info(f"JSON schema: \n{json_schema}")
        self.logger.info(f"User prompt: \n{user_prompt}")

        client = AsyncInferenceClient(
            api_key=os.getenv("HUGGINGFACE_API_KEY"),
            provider=HUGGINGFACE_MODELS_PROVIDERS.get(model, "auto")
        )

        chunks: list[str] = []

        async with AsyncInferenceClient(
            api_key=os.getenv("HUGGINGFACE_API_KEY"),
            provider=HUGGINGFACE_MODELS_PROVIDERS.get(model, "auto"),
            timeout=300.0,
        ) as client:
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                stream=True,
                response_format=response_format,
                **parameters,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    chunks.append(chunk.choices[0].delta.content)

        response = "".join(chunks)
        self.logger.info(f"Response from LLM:\n{response}")
        return response