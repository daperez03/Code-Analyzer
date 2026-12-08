from domain.entities import File, Weakness, Evaluation
from collections import defaultdict
from pydantic import BaseModel
from typing import List, Dict

class TestCase(BaseModel):
    name: str
    weaknesses: Dict[str, List[Weakness]] = defaultdict(list)
    evaluations: List[Evaluation] = []
    files: List[File] = []
    responses: Dict[str, List[str]] = defaultdict(list)

    def __str__(self):
        test_case_str = f"Test Case: {self.name}\n"
        test_case_str += f"Files:\n"
        for file in self.files:
            test_case_str += f"Path: {file.path}\n"
            test_case_str += f"Weaknesses:\n"
            for weakness in self.weaknesses[file.path]:
                test_case_str += f"{str(weakness)}\n"
        return test_case_str

    def add_case(self, file: File, weaknesses: List[Weakness]):
        if file not in self.files:
            self.files.append(file)
            self.weaknesses[file.path].extend(weaknesses)
        else:
            raise ValueError(
                f"File {file.path} already exists in the test case.")

    def add_evaluation(self, evaluation: Evaluation):
        if evaluation not in self.evaluations:
            self.evaluations.append(evaluation)
        else:
            raise ValueError(f"Evaluation {evaluation.id} already exists in the test case.")

    def add_response(self, path, response: str):
        self.responses[path].append(response)