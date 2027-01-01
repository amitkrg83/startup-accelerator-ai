from config.azure_client import get_azure_client
from config.settings import settings

from models.review_model import ReviewResult
from models.pitch_model import PitchResult

from prompts.review_prompt import (
    RESEARCH_REVIEW_PROMPT,
    FUNDING_REVIEW_PROMPT,
    REVIEW_OUTPUT_PROMPT
)
from monitoring import record_usage

class PeerReviewer:

    def __init__(self):

        self.client = get_azure_client()

        self.model = settings.chat_deployment

    def review(
        self,
        reviewer: str,
        source_data,
        pitch: PitchResult
    ) -> ReviewResult:

        print(f"\n[{reviewer}] Reviewing pitch deck...")

        prompts = {
            "Research Agent": RESEARCH_REVIEW_PROMPT,
            "Funding Advisor": FUNDING_REVIEW_PROMPT
        }

        system_prompt = (
            prompts[reviewer]
            + "\n"
            + REVIEW_OUTPUT_PROMPT
        )

        user_prompt = f"""
        ORIGINAL AGENT OUTPUT:

        {source_data.model_dump_json(indent=2)}

        CURRENT PITCH DECK:

        {pitch.model_dump_json(indent=2)}

        Review the pitch and provide actionable feedback.
        """

        response = self.client.chat.completions.create(

            model=self.model,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            response_format={
                "type": "json_object"
            }
        )

        record_usage(response)

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Empty review response.")

        result = ReviewResult.model_validate_json(
            content
        )

        result.reviewer = reviewer

        # Enforce approval rules
        result.approved = (
            result.approved
            and result.score >= 80
            and not result.issues
        )

        print(f"[{reviewer}] Score: {result.score}/100")

        print(f"[{reviewer}] Approved: {result.approved}")

        if response.usage:
            print(
                f"[{reviewer}] Review tokens:",
                response.usage.total_tokens
            )

        return result