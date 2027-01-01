from pydantic import BaseModel, Field


class ReviewResult(BaseModel):

    reviewer: str

    score: int = Field(ge=0, le=100)

    approved: bool

    strengths: list[str]

    issues: list[str]

    recommendations: list[str]

    review_summary: str