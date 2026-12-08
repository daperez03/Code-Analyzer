from infrastructure.repositories import IDatasetRepository, CodeQLDatasetRepository, NISTDatasetRepository
from infrastructure.repositories import IBenchmarkRepository, BenchmarkRepository
from infrastructure.repositories import IEvaluatorRepository, EvaluatorRepository
from infrastructure.repositories import ILLMRepository, LocalLLMRepository
from infrastructure.services import CodeService
from domain.services import ICodeService
from application.use_cases import IBenchmarkUseCase, BenchmarkUseCase
from application.use_cases import IEvaluatorUseCase, EvaluatorUseCase
from application.use_cases import ILLMUseCase, LLMUseCase
from domain.constants import EVALUATOR_USER_PROMPT, EVALUATOR_SYSTEM_PROMPT, EVALUATOR_JSON_SCHEMA
from domain.constants import LLM_MODEL, LLM_PARAMETERS
import logging

logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.FileHandler("resources/logs/analyzer.log", mode="a", encoding="utf-8"),
    ]
)

code_service: ICodeService = CodeService()
dataset_repository: IDatasetRepository = NISTDatasetRepository(code_service)
# dataset_repository: IDatasetRepository = CodeQLDatasetRepository(code_service)

llm_repository: ILLMRepository = LocalLLMRepository()
llm_use_case: ILLMUseCase = LLMUseCase(llm_repository=llm_repository)

evaluator_repository: IEvaluatorRepository = EvaluatorRepository(
    model=LLM_MODEL,
    user_prompt=EVALUATOR_USER_PROMPT,
    system_prompt=EVALUATOR_SYSTEM_PROMPT,
    json_schema=EVALUATOR_JSON_SCHEMA,
    parameters=LLM_PARAMETERS,
    llm_repository=llm_repository,
    code_service=code_service
)
evaluator_use_case: IEvaluatorUseCase = EvaluatorUseCase(
    evaluator_repository=evaluator_repository)

benchmark_repository: IBenchmarkRepository = BenchmarkRepository(
    code_service=code_service,
    datasetRepository=dataset_repository)
benchmark_use_case: IBenchmarkUseCase = BenchmarkUseCase(
    benchmark_repository=benchmark_repository)