from urllib import response

from config.azure_client import get_azure_client
from config.settings import settings

from models.research_model import ResearchResult
from models.funding_model import FundingResult

from prompts.funding_prompt import FUNDING_SYSTEM_PROMPT
from monitoring import record_usage

class FundingAgent:

    def __init__(self):

        self.client = get_azure_client()
        self.model = settings.chat_deployment
        self.name = "Funding Advisor"

    def run(
        self,
        research_result: ResearchResult
    ) -> FundingResult:

        print(
            f"\n[{self.name}] Analyzing research results..."
        )

        research_json = research_result.model_dump_json(
            indent=2
        )

        response = self.client.chat.completions.create(

            model=self.model,

            messages=[
                {
                    "role": "system",
                    "content": FUNDING_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": (
                        "Analyze the following startup research "
                        "and recommend suitable funding options.\n\n"
                        f"{research_json}"
                    )
                }
            ],

            response_format={
                "type": "json_object"
            }
        )

        record_usage(response)

        content = response.choices[0].message.content

        if not content:
            raise ValueError(
                "Empty response from Funding Advisor."
            )

        funding_result = FundingResult.model_validate_json(
            content
        )

        for program in funding_result.funding_programs:
            program.verification_required = True

        print(
            f"[{self.name}] Funding analysis completed!"
        )

        if response.usage:

            print(
                f"[{self.name}] Total tokens:",
                response.usage.total_tokens
            )

        return funding_result