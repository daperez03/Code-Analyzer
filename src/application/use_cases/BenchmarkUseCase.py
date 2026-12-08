from application.use_cases import IBenchmarkUseCase
from infrastructure.repositories import IBenchmarkRepository
from typing import List

class BenchmarkUseCase(IBenchmarkUseCase):
    def __init__(self, benchmark_repository: IBenchmarkRepository):
        self.benchmark_repository: IBenchmarkRepository = benchmark_repository

    async def execute(
        self, 
        id_prefix: str,
        dataset: str,
        runs: range | int,
        model: str,
        user_prompt: str,
        system_prompt: str,
        json_schema: str,
        parameters: dict,
        save_path: str,
    ) -> dict:
        await self.benchmark_repository.execute(
            id_prefix=id_prefix,
            runs=runs,
            model=model,
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            json_schema=json_schema,
            parameters=parameters,
            dataset=dataset,
            save_path=save_path,
        )