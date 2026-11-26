from __future__ import annotations

from pydantic import BaseModel, Field


class RecognitionCandidate(BaseModel):
    product_id: int
    product_name: str
    similarity: float = Field(ge=0.0, le=1.0)


class RecognitionResult(BaseModel):
    status: str
    message: str
    candidates: list[RecognitionCandidate] = []
    frame_processed: bool = False
