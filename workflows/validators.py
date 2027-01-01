from models.research_model import ResearchResult
from models.funding_model import FundingResult
from models.pitch_model import PitchResult


class AgentValidator:

    @staticmethod
    def validate_research(result: ResearchResult):

        if not result.domain.strip():
            raise ValueError("Research domain is missing.")

        if not result.recommended_startup_idea.strip():
            raise ValueError("Startup idea is missing.")

        if len(result.market_trends) < 3:
            raise ValueError("Insufficient market trends.")

        if len(result.competitors) < 3:
            raise ValueError("Insufficient competitors.")

        print("[Validation] Research output validated.")


    @staticmethod
    def validate_funding(
        research: ResearchResult,
        funding: FundingResult
    ):

        if (
            research.domain.strip().lower()
            != funding.domain.strip().lower()
        ):
            raise ValueError("Funding domain mismatch.")

        if len(funding.funding_programs) < 3:
            raise ValueError("Insufficient funding programs.")

        if not funding.recommended_funding_stage.strip():
            raise ValueError("Funding stage is missing.")

        if not funding.recommended_use_of_funds:
            raise ValueError("Use of funds is missing.")

        print("[Validation] Funding output validated.")


    @staticmethod
    def validate_pitch(
        research: ResearchResult,
        pitch: PitchResult
    ):

        if (
            research.domain.strip().lower()
            != pitch.domain.strip().lower()
        ):
            raise ValueError("Pitch domain mismatch.")

        if len(pitch.slides) != 12:
            raise ValueError("Exactly 12 slides required.")

        if len(pitch.investor_questions) < 5:
            raise ValueError("Insufficient investor questions.")

        if not pitch.elevator_pitch.strip():
            raise ValueError("Elevator pitch is missing.")

        for slide in pitch.slides:

            if not slide.speaker_notes.strip():
                raise ValueError(
                    f"Missing notes for slide {slide.slide_number}"
                )

        print("[Validation] Pitch output validated.")