from pydantic import BaseModel, Field


class FundingProgram(BaseModel):

    program_name: str

    funding_type: str

    description: str

    eligibility_criteria: str

    relevance_to_startup: str

    application_process: str

    verification_required: bool = True


class FundingResult(BaseModel):

    domain: str

    startup_idea: str

    recommended_funding_stage: str

    funding_programs: list[FundingProgram] = Field(
        min_length=3
    )

    funding_strategy: list[str] = Field(
        min_length=3
    )

    recommended_use_of_funds: list[str]

    investor_expectations: list[str]

    funding_risks: list[str]

    next_steps: list[str]