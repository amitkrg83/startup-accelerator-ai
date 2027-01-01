from pydantic import BaseModel, Field


class PitchSlide(BaseModel):

    slide_number: int

    title: str

    key_points: list[str] = Field(min_length=3)

    speaker_notes: str

    suggested_visual: str


class PitchResult(BaseModel):

    startup_name: str

    tagline: str

    domain: str

    elevator_pitch: str

    slides: list[PitchSlide] = Field(
        min_length=12,
        max_length=12
    )

    investor_questions: list[str] = Field(
        min_length=5
    )

    closing_statement: str