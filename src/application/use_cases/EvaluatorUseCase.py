from infrastructure.repositories import IEvaluatorRepository
from application.use_cases import IEvaluatorUseCase
from domain.entities import File

class EvaluatorUseCase(IEvaluatorUseCase):
    def __init__(self, evaluator_repository: IEvaluatorRepository):
        self.evaluator_repository = evaluator_repository

    async def evaluate(self, file: File) -> File:
        return await self.evaluator_repository.evaluate(file)