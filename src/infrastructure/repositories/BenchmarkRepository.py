from infrastructure.repositories import IBenchmarkRepository, IEvaluatorRepository
from infrastructure.repositories import HuggingFaceLLMRepository, EvaluatorRepository
from infrastructure.repositories import LocalLLMRepository, GoogleLLMRepository
from infrastructure.repositories import IDatasetRepository
from domain.entities import TestCase, Dataset, File
from domain.services import ICodeService
from domain.constants import GOOGLE_LLM_SUPPORTED_MODELS, HUGGINGFACE_LLM_SUPPORTED_MODELS
from domain.constants import LOCAL_LLM_SUPPORTED_MODELS
from tqdm import tqdm
import logging
import asyncio
import copy
import os

class BenchmarkRepository(IBenchmarkRepository):
    def __init__(
        self, 
        code_service: ICodeService,
        datasetRepository: IDatasetRepository):
        self.llm_repositories = {}
        self.logger = logging.getLogger(__name__)
        self.code_service: ICodeService = code_service
        self.datasetRepository: IDatasetRepository = datasetRepository

    def _get_evaluator(
        self, 
        model: str, 
        user_prompt: str, 
        system_prompt: str,
        json_schema: str,
        parameters: dict) -> IEvaluatorRepository:
        llm_repository = None
        if model in LOCAL_LLM_SUPPORTED_MODELS:
            if LocalLLMRepository.__name__ not in self.llm_repositories:
                self.llm_repositories[LocalLLMRepository.__name__] = LocalLLMRepository()
            llm_repository = self.llm_repositories[LocalLLMRepository.__name__]
        elif model in GOOGLE_LLM_SUPPORTED_MODELS:
            if GoogleLLMRepository.__name__ not in self.llm_repositories:
                self.llm_repositories[GoogleLLMRepository.__name__] = GoogleLLMRepository()
            llm_repository = self.llm_repositories[GoogleLLMRepository.__name__]
        elif model in HUGGINGFACE_LLM_SUPPORTED_MODELS:
            if HuggingFaceLLMRepository.__name__ not in self.llm_repositories:
                self.llm_repositories[HuggingFaceLLMRepository.__name__] = HuggingFaceLLMRepository()
            llm_repository = self.llm_repositories[HuggingFaceLLMRepository.__name__]
        else:
            raise ValueError(f"Model {model} is not supported.")
        return EvaluatorRepository(
            model=model,
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            json_schema=json_schema,
            parameters=parameters,
            llm_repository=llm_repository,
            code_service=self.code_service
        )

    async def _execute_test_case(
        self,
        test_case: TestCase,
        evaluator_repository: IEvaluatorRepository,
        progress_bar: tqdm,
        semaphore: asyncio.Semaphore) -> None:
        self.logger.info(f"Executing test case {test_case.name}")

        async def _evaluate_file(file: File) -> tuple[str, str]:
            async with semaphore:
                self.logger.info(f"Executing file {file.path}")
                _, response = await evaluator_repository.evaluate(file)
                progress_bar.update(1)
                return file.path, response

        results = await asyncio.gather(
            *(_evaluate_file(file) for file in test_case.files)
        )

        for file_path, response in results:
            test_case.add_response(file_path, response)

    async def execute(
        self, 
        id_prefix: str,
        runs: int | range,
        dataset: str,
        model: str,
        user_prompt: str,
        system_prompt: str,
        json_schema: str,
        parameters: dict,
        save_path: str) -> dict:
        runs = range(runs) if isinstance(runs, int) else runs
        self.logger.info(f"Starting benchmark {id_prefix}")
        dataset = self.datasetRepository.read_dataset(dataset)
        datasets = [copy.deepcopy(dataset) for _ in runs]
        progress_bar = tqdm(
            total=len(list(runs)) * sum(len(tc.files) for tc in dataset.test_cases),
            desc="Executing benchmark",
            unit="File"
        )
        for i, run in enumerate(runs):
            semaphore = asyncio.Semaphore(5)
            root_logger = logging.getLogger()
            id = f"{id_prefix}_R{run+1}"
            handler = logging.FileHandler(
                f"resources/logs/{id}.log", mode='w', encoding='utf-8')
            handler.setFormatter(
                logging.Formatter(
                '%(asctime)s - %(levelname)s - %(name)s - %(message)s'))
            root_logger.addHandler(handler)
            self.logger.info(f"Starting run {id}")
            dataset: Dataset = datasets[i]
            self.logger.info(f"Selected dataset is {dataset.name}")
            self.logger.info(f"Selected model is {model}")
            self.logger.info(f"Used parameters are {parameters}")
            evaluator_repository = self._get_evaluator(
                model=model,
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                json_schema=json_schema,
                parameters=parameters
            )
            await asyncio.gather(
                *(
                    self._execute_test_case(
                        test_case=test_case,
                        evaluator_repository=evaluator_repository,
                        progress_bar=progress_bar,
                        semaphore=semaphore,
                    )
                    for test_case in dataset.test_cases
                )
            )
            self.logger.info(f"Evaluating results for run {run+1}/{runs}")
            result_path = os.path.join(save_path, f"{id}.json")
            os.makedirs(save_path, exist_ok=True)
            with open(result_path, "w", encoding="utf-8") as f:
                dataset_json = dataset.model_dump_json(indent=2)
                f.write(dataset_json)
                self.logger.info(
                    f"Saved results for run {run+1}/{runs} to {result_path}")
            root_logger.removeHandler(root_logger.handlers[-1])
