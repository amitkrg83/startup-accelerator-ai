from pathlib import Path

from agents.pitch_agent import PitchAgent
from models.research_model import ResearchResult
from models.funding_model import FundingResult


def main():

    print("=" * 60)
    print("STARTUP ACCELERATOR AI")
    print("PITCH COACH TEST")
    print("=" * 60)

    output_directory = Path("outputs")

    # Load Research Agent output
    research_file = output_directory / "research_result.json"

    research_result = ResearchResult.model_validate_json(
        research_file.read_text(encoding="utf-8")
    )

    print("\nResearch results loaded successfully!")

    # Load Funding Advisor output
    funding_file = output_directory / "funding_result.json"

    funding_result = FundingResult.model_validate_json(
        funding_file.read_text(encoding="utf-8")
    )

    print("Funding results loaded successfully!")

    # Initialize Pitch Coach
    agent = PitchAgent()

    # Pass both agent outputs
    result = agent.run(
        research_result=research_result,
        funding_result=funding_result
    )

    # Display pitch information
    print("\n" + "=" * 60)

    print("STARTUP NAME:", result.startup_name)
    print("TAGLINE:", result.tagline)

    print("\nELEVATOR PITCH:")
    print(result.elevator_pitch)

    print("\nTOTAL SLIDES:", len(result.slides))

    # Display individual slides
    for slide in result.slides:

        print("\n" + "-" * 60)

        print(
            f"SLIDE {slide.slide_number}: "
            f"{slide.title}"
        )

        print("-" * 60)

        for point in slide.key_points:
            print(f"  • {point}")

        print("\nSpeaker Notes:")
        print(slide.speaker_notes)

        print("\nSuggested Visual:")
        print(slide.suggested_visual)

    # Display investor questions
    print("\n" + "=" * 60)
    print("POTENTIAL INVESTOR QUESTIONS")
    print("=" * 60)

    for index, question in enumerate(
        result.investor_questions,
        start=1
    ):
        print(f"{index}. {question}")

    print("\nCLOSING STATEMENT:")
    print(result.closing_statement)

    # Save JSON output
    output_file = output_directory / "pitch_result.json"

    output_file.write_text(
        result.model_dump_json(indent=4),
        encoding="utf-8"
    )

    print(f"\nPitch deck saved to: {output_file}")


if __name__ == "__main__":
    main()