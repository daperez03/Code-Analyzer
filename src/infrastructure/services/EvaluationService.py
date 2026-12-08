
from domain.services import IEvaluationService
from domain.entities import Dataset, Weakness, File, Evaluation
import difflib


class EvaluationService(IEvaluationService):

    def __init__(self):
        pass

    @staticmethod
    def _normalize_code(code: str) -> str:
        """
        Normalize whitespace to reduce formatting differences.
        """
        return " ".join(code.split())

    @staticmethod
    def _fuzzy_substring_match(
        expected_code: str,
        detected_code: str,
        max_block_size: int = 7
    ) -> tuple[bool, float, str]:
        """
        Compare expected code against consecutive blocks of detected code.

        Returns:
            - best_similarity (float): The highest similarity score found.
        """
        if not expected_code.strip() or not detected_code.strip():
            return False, 0.0, ""

        expected = EvaluationService._normalize_code(expected_code)

        lines = [
            line.strip()
            for line in detected_code.splitlines()
            if line.strip()
        ]
        best_similarity = 0.0

        for block_size in range(1, min(max_block_size, len(lines)) + 1):
            for i in range(len(lines) - block_size + 1):

                block = " ".join(lines[i:i + block_size])
                normalized_block = EvaluationService._normalize_code(block)

                similarity = difflib.SequenceMatcher(
                    None,
                    expected,
                    normalized_block
                ).ratio()

                if similarity > best_similarity:
                    best_similarity = similarity

        return best_similarity

    def _evaluate_weakness(
        self,
        file: File,
        expected_weakness: Weakness
    ) -> Evaluation:
        for weakness in file.weaknesses:
            if weakness.weakness != expected_weakness.weakness: continue
            similarity = (
                self._fuzzy_substring_match(
                    expected_weakness.code,
                    weakness.code,
                    max_block_size=7
                )
            )
            if similarity >= 0.8:
                return Evaluation(
                    category="True Positive",
                    expected_weakness_id=expected_weakness.id,
                    predicted_weakness_id=weakness.id,
                    sliding_window_similarity=similarity
                )
        return Evaluation(
            category="False Negative",
            expected_weakness_id=expected_weakness.id,
            predicted_weakness_id=None,
            sliding_window_similarity=None
        )

    def evaluate(self, dataset: Dataset) -> Dataset:
        for test_case in dataset.test_cases:
            for path, weaknesses in test_case.weaknesses.items():
                file = next((f for f in test_case.files if f.path == path), None)
                found_weaknesses = []
                for weakness in weaknesses:
                    evaluation = self._evaluate_weakness(file, weakness)
                    if evaluation.predicted_weakness_id:
                        w = next((w for w in file.weaknesses 
                            if w.id == evaluation.predicted_weakness_id))
                        found_weaknesses.append(w)
                    test_case.add_evaluation(evaluation)
                for weakness in file.weaknesses:
                    if weakness not in found_weaknesses:
                        test_case.add_evaluation(
                            Evaluation(
                                category="False Positive",
                                expected_weakness_id=None,
                                predicted_weakness_id=weakness.id,
                                sliding_window_similarity=None
                            )
                        )
        return dataset
