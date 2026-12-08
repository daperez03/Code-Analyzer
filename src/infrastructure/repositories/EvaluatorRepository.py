from infrastructure.repositories import IEvaluatorRepository
from infrastructure.repositories import ILLMRepository
from infrastructure.parsers import MarkdownParser
from domain.constants import EVALUATOR_CWES, EVALUATOR_TYPES, EVALUATOR_SEVERITIES
from domain.entities import File, Weakness
from domain.services import ICodeService
import logging
import json

class EvaluatorRepository(IEvaluatorRepository):

    def __init__(
        self, 
        model: str, 
        user_prompt: str, 
        system_prompt: str,
        json_schema: str,
        parameters: dict, 
        llm_repository: ILLMRepository,
        code_service: ICodeService,
        attempts: int = 5):
        self.model: str = model
        self.user_prompt: str = user_prompt
        self.system_prompt: str = system_prompt
        self.json_schema: str = json_schema
        self.parameters: dict = parameters
        self.llm_repository: ILLMRepository = llm_repository
        self.code_service: ICodeService = code_service
        self.attempts: int = attempts
        self.markdown_parser: MarkdownParser = MarkdownParser()
        self.logger = logging.getLogger(__name__)

    def _build_weakness(self, weakness_dict: dict) -> Weakness:
        if weakness_dict.get("type", "") not in EVALUATOR_TYPES: return None
        if weakness_dict.get("weakness", "") not in EVALUATOR_CWES: return None
        if not weakness_dict.get("description", ""): return None
        if weakness_dict.get("severity", "") not in EVALUATOR_SEVERITIES: return None
        if not weakness_dict.get("code", ""): return None
        if not weakness_dict.get("justification", ""): return None
        weakness = Weakness(
            type=weakness_dict.get("type"),
            weakness=weakness_dict.get("weakness"),
            description=weakness_dict.get("description"),
            severity=weakness_dict.get("severity"),
            code=weakness_dict.get("code"),
            justification=weakness_dict.get("justification")
        )
        self.logger.info(f"{weakness.weakness} weakness found")
        self.logger.info(f"Weakness type is {weakness.type}")
        self.logger.info(f"Weakness severity is {weakness.severity}")
        self.logger.info(f"Weakness description is {weakness.description}")
        self.logger.info(f"Weakness justification is {weakness.justification}")
        self.logger.info(f"The weakness is in the following code: {weakness.code}")
        return weakness


    async def _evaluate(self, path: str, code: str) -> list[Weakness]:
        weaknesses = []
        code = self.code_service.remove_empty_lines(code)
        for _ in range(self.attempts):
            try:
                user_prompt = self.user_prompt.format(code=code)
                response = await self.llm_repository.create_message(
                    model=self.model,
                    user_prompt=user_prompt,
                    system_prompt=self.system_prompt,
                    json_schema=self.json_schema,
                    parameters=self.parameters,
                    )
                weaknesses_dict = json.loads(response)["weaknesses"]
                for weakness_dict in weaknesses_dict:
                    weakness = self._build_weakness(weakness_dict)
                    if weakness: weaknesses.append(weakness)
                    else: self.logger.warning(f"The following vulnerability is incorrect: {weakness_dict}")
                return weaknesses, response
            except Exception as e:
                self.logger.exception(f"Error evaluating file {path}")
                self.logger.info(f"Trying to evaluate the file {path} again...")

        raise Exception(f"Failed to evaluate file {path} after {self.attempts} attempts.")

    async def evaluate(self, file: File) -> tuple[File, str]:
        # self.logger.info(f"Evaluating file {file.path}")
        # units = self.code_service.extract_code_units(file)
        # for index in range(0, len(units), 3):
        #     unit_batch = "\n".join(units[index:index + 3])
        #     weaknesses, response = await self._evaluate(file.path, unit_batch)
        #     file.weaknesses.extend(weaknesses)
        # return file, ""
        self.logger.info(f"Evaluating file {file.path}")
        weaknesses, response = await self._evaluate(file.path, file.content)
        file.weaknesses.extend(weaknesses)
        return file, response
