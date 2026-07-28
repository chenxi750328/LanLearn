from __future__ import annotations

from pydantic import BaseModel, Field


class AlignError(BaseModel):
    op: str  # sub|ins|del
    ref: str | None = None
    hyp: str | None = None


class PronunciationDetails(BaseModel):
    hypothesis: str
    target_phonemes: list[str]
    aligned_errors: list[AlignError] = Field(default_factory=list)


class PronunciationScore(BaseModel):
    """Adapter output (no word_id)."""

    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    model: str
    engine: str
    details: PronunciationDetails


class PronunciationResult(BaseModel):
    """API response."""

    word_id: int
    score: float = Field(ge=0.0, le=1.0)
    feedback: str
    model: str
    engine: str
    details: PronunciationDetails
