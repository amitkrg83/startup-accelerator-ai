from pydantic import BaseModel, Field


class ResearchResult(BaseModel):

    domain: str

    industry_overview: str

    market_trends: list[str] = Field(min_length=3)

    customer_problems: list[str] = Field(min_length=3)

    target_customers: list[str] = Field(min_length=3)

    competitors: list[str] = Field(min_length=3)

    business_opportunities: list[str] = Field(min_length=3)

    recommended_startup_idea: str

    unique_value_proposition: str

    risks: list[str] = Field(min_length=3)