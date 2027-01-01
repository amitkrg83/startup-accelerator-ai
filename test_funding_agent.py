from pathlib import Path

from agents.funding_agent import FundingAgent
from models.research_model import ResearchResult


def main():

    print("=" * 60)
    print("STARTUP ACCELERATOR AI")
    print("FUNDING ADVISOR TEST")
    print("=" * 60)

    # Load previous Research Agent output
    research_file = Path(
        "outputs/research_result.json"
    )

    if not research_file.exists():

        raise FileNotFoundError(
            "Run the Research Agent first."
        )

    research_result = ResearchResult.model_validate_json(
        research_file.read_text(encoding="utf-8")
    )

    print("\nResearch loaded successfully!")

    print("\nDomain:")
    print(research_result.domain)

    print("\nStartup Idea:")
    print(research_result.recommended_startup_idea)

    # Initialize Funding Advisor
    agent = FundingAgent()

    # Pass research results to Funding Advisor
    result = agent.run(research_result)

    print("\nFUNDING ANALYSIS RESULT")
    print("=" * 60)

    print(result.model_dump_json(indent=4))

    # Save funding results
    output_file = Path(
        "outputs/funding_result.json"
    )

    output_file.write_text(
        result.model_dump_json(indent=4),
        encoding="utf-8"
    )

    print(f"\nFunding results saved to: {output_file}")


if __name__ == "__main__":
    main()