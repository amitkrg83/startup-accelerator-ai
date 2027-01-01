from pathlib import Path

from memory.memory_service import MemoryService

from models.research_model import ResearchResult
from models.funding_model import FundingResult
from models.pitch_model import PitchResult


def main():

    print("=" * 60)
    print("VECTOR MEMORY TEST")
    print("=" * 60)

    memory = MemoryService()

    founder_id = "founder_001"

    output_directory = Path("outputs")

    # Load research results
    research = ResearchResult.model_validate_json(
        (output_directory / "research_result.json")
        .read_text(encoding="utf-8")
    )

    # Load funding results
    funding = FundingResult.model_validate_json(
        (output_directory / "funding_result.json")
        .read_text(encoding="utf-8")
    )

    # Load pitch results
    pitch = PitchResult.model_validate_json(
        (output_directory / "pitch_result.json")
        .read_text(encoding="utf-8")
    )

    print("\nSaving Research Agent memory...")

    memory.save_memory(
        founder_id=founder_id,
        agent_name="Research Agent",
        domain=research.domain,
        content=research.model_dump_json()
    )

    print("\nSaving Funding Advisor memory...")

    memory.save_memory(
        founder_id=founder_id,
        agent_name="Funding Advisor",
        domain=research.domain,
        content=funding.model_dump_json()
    )

    print("\nSaving Pitch Coach memory...")

    memory.save_memory(
        founder_id=founder_id,
        agent_name="Pitch Coach",
        domain=research.domain,
        content=pitch.model_dump_json()
    )

    print(
        "\nTotal documents:",
        memory.vector_store.count()
    )

    # Semantic search
    query = (
        "What funding opportunities are available "
        "for AI-powered banking reconciliation startups?"
    )

    print("\nSearching vector memory...")
    print("Query:", query)

    results = memory.retrieve_memory(
        founder_id=founder_id,
        query=query,
        top_k=3
    )

    for index, result in enumerate(results, start=1):

        print("\n" + "-" * 60)

        print(f"RESULT {index}")

        print(
            "Agent:",
            result["metadata"]["agent_name"]
        )

        print(
            "Domain:",
            result["metadata"]["domain"]
        )

        print(
            "Cosine distance:",
            round(result["distance"], 4)
        )

        print(
            "Content:",
            result["document"][:300]
        )

    assert len(results) == 3

    # Validate founder memory isolation
    other_results = memory.retrieve_memory(
        founder_id="founder_002",
        query=query
    )

    assert len(other_results) == 0

    print("\nVector memory test successful!")


if __name__ == "__main__":
    main()