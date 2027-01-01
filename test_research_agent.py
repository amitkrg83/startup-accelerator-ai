from pathlib import Path

from agents.research_agent import ResearchAgent


def main():

    print("=" * 60)
    print("STARTUP ACCELERATOR AI")
    print("RESEARCH AGENT TEST")
    print("=" * 60)

    domain = input("\nEnter startup domain: ")

    agent = ResearchAgent()

    result = agent.run(domain)

    print("\nRESEARCH RESULT")
    print("=" * 60)

    print(result.model_dump_json(indent=4))

    # Save research output
    output_directory = Path("outputs")

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = output_directory / "research_result.json"

    output_file.write_text(
        result.model_dump_json(indent=4),
        encoding="utf-8"
    )

    print(f"\nResearch saved to: {output_file}")


if __name__ == "__main__":
    main()