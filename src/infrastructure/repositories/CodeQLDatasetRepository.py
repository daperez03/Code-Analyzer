from domain.entities import TestCase, Dataset, File, Weakness
from infrastructure.repositories import IDatasetRepository
from domain.constants import EVALUATOR_CWES
from domain.services import ICodeService
from collections import defaultdict
from typing import List, Dict
import json
import re
import os


class CodeQLDatasetRepository(IDatasetRepository):

    def __init__(
        self,
        code_service: ICodeService
    ):
        self.code_service: ICodeService = code_service

    def _read_test_case(self, weakness_list: list, dataset_name: str, path: str) -> TestCase:
        test_case = TestCase(name = path)
        weaknesses: Dict[File, List[Weakness]] = defaultdict(list)
        path = os.path.join(
            "resources",
            "datasets", 
            dataset_name,
            path
        )
        content = ""
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        file = File(path=path, content=content)
        file = self.code_service.remove_comments(file)
        content = file.content


        for weakness_dict in weakness_list:
            start_line = weakness_dict["start_line"]
            end_line = weakness_dict["end_line"]
            description = weakness_dict["description"]
            justification = weakness_dict["justification"]
            code = (content.splitlines(keepends=True)[start_line:end_line])
            if not code: continue
            code = "".join(code)
            for weakness_id in weakness_dict["weaknesses"]:
                if not weakness_id in EVALUATOR_CWES: continue
                weaknesses[file].append(
                    Weakness(
                        type="N/A",
                        weakness=weakness_id,
                        description=description,
                        severity="N/A",
                        code=code,
                        justification=justification
                    )
                )

        for file, weakness_list in weaknesses.items():
            if weakness_list:
                test_case.add_case(file=file, weaknesses=weakness_list)
        return test_case if test_case.files else None

    def _load_rules(self, rules_dict:Dict) -> Dict:
        rules = defaultdict(list)
        for rule_dict in rules_dict:
            id = rule_dict["id"]
            tags = rule_dict["properties"]["tags"]
            if id in rules: continue
            for tag in tags:
                match = re.search(r"external/cwe/(cwe-\d+)", tag, re.IGNORECASE)
                if match:
                    cwe = match.group(1).upper()
                    rules[id].append(cwe)
        return rules

    def _load_test_cases(self, metadata: dict) -> Dict[str, List]:
        rules = self._load_rules(metadata["tool"]["driver"]["rules"])
        results = metadata["results"]
        test_cases: Dict[str, List] = defaultdict(list)
        for result in results:
            ruleId = result["ruleId"]
            location = result["locations"][0]
            path = location["physicalLocation"]["artifactLocation"]["uri"]
            description = result["message"]["text"]
            start_line = location["physicalLocation"]["region"]["startLine"] - 1
            end_line = start_line + 1
            if "endLine" in location["physicalLocation"]["region"]:
                end_line = location["physicalLocation"]["region"]["endLine"] + 1
            test_cases[path].append({
                "ruleId": ruleId,
                "start_line": start_line,
                "end_line": end_line,
                "weaknesses": rules[ruleId],
                "description": description,
                "justification": description,
            })
        return test_cases

    def read_dataset(self, dataset_name: str) -> Dataset:
        path = os.path.join("resources", "datasets", dataset_name, "sarifs.json")
        dataset = Dataset(name=dataset_name)
        metadata = {}
        with open(path, "r") as f:
            metadata = json.load(f)["runs"][0]
        test_case_dicts = self._load_test_cases(metadata)
        for path, test_case_dict in test_case_dicts.items():
            test_case = self._read_test_case(test_case_dict, dataset_name, path)
            if test_case: dataset.test_cases.append(test_case)
        return dataset


