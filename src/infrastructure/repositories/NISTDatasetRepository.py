from domain.entities import TestCase, Dataset, File, Weakness
from infrastructure.repositories import IDatasetRepository
from domain.services import ICodeService
from domain.constants import EVALUATOR_CWES
from collections import defaultdict
from typing import List, Dict
import json
import os


class NISTDatasetRepository(IDatasetRepository):

    def __init__(
        self,
        code_service: ICodeService
    ):
        self.code_service: ICodeService = code_service

    def _read_test_case(self, test_case_metadata: dict, dataset_name: str) -> TestCase:
        test_case = TestCase(name = test_case_metadata["identifier"])
        weaknesses: Dict[File, List[Weakness]] = defaultdict(list)

        for run in test_case_metadata["sarif"]["runs"]:
            for result in run["results"]:
                weakness_id = result["ruleId"]
                description = result["message"]["text"]
                if not weakness_id in EVALUATOR_CWES: continue
                for location in result["locations"]:
                    path = os.path.join(
                        "resources",
                        "datasets", 
                        dataset_name,
                        location["physicalLocation"]["artifactLocation"]["uri"]
                    )
                    start_line = location["physicalLocation"]["region"]["startLine"] - 1
                    end_line = start_line + 1
                    if "endLine" in location["physicalLocation"]["region"]:
                        end_line = location["physicalLocation"]["region"]["endLine"] + 1

                    content = ""
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                    file = File(path=path,content=content)
                    file = self.code_service.remove_comments(file)
                    content = file.content
                    code = (content.splitlines(keepends=True)[start_line:end_line])
                    if not code: continue
                    code = "".join(code)
                    weaknesses[file].append(
                        Weakness(
                            type="N/A",
                            weakness=weakness_id,
                            description=description,
                            severity="N/A",
                            code=code,
                            justification=description
                        )
                    )

        for file, weakness_list in weaknesses.items():
            if weakness_list:
                test_case.add_case(file=file, weaknesses=weakness_list)
        return test_case if test_case.files else None

    def read_dataset(self, dataset_name: str) -> Dataset:
        path = os.path.join("resources", "datasets", dataset_name, "sarifs.json")
        dataset = Dataset(name=dataset_name)
        metadata = {}
        with open(path, "r") as f:
            metadata = json.load(f)
        for test_case_metadata in metadata["testCases"]:
            test_case = self._read_test_case(test_case_metadata, dataset_name)
            if test_case: dataset.test_cases.append(test_case)
        return dataset