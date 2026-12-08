from pydantic import BaseModel
import uuid

class Evaluation(BaseModel):
    id: str
    category: str
    expected_weakness_id: str | None = None
    predicted_weakness_id: str | None = None
    sliding_window_similarity: float | None = None

    def __init__(
        self,
        category,
        id: str = None,
        expected_weakness_id=None,
        predicted_weakness_id=None,
        sliding_window_similarity=None
    ):
        super().__init__(
            id=id or str(uuid.uuid4()),
            category=category, 
            expected_weakness_id=expected_weakness_id, 
            predicted_weakness_id=predicted_weakness_id,
            sliding_window_similarity=sliding_window_similarity)

    def __eq__(self, other):
        if not isinstance(other, Evaluation):
            return NotImplemented
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)