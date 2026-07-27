from pydantic import BaseModel, Field


class PronunciationScore(BaseModel):
    """Adapter output (no word_id)."""

    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    model: str


class PronunciationResult(BaseModel):
    """API response."""

    word_id: int
    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    model: str
