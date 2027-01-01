from workflows.graph import build_workflow
from monitoring import run_monitored

def main():

    print("=" * 60)
    print("STARTUP ACCELERATOR AI")
    print("Multi-Agent Workflow Planner")
    print("=" * 60)

    domain = input("\nEnter startup domain: ").strip()

    if not domain:
        print("Startup domain is required.")
        return

    # Initialize workflow
    workflow = build_workflow()

    # Initialize shared state
    initial_state = {
    "domain": domain,
    "founder_id": "founder_001",
    "memory_enabled": True,
    "retrieved_memories": [],
    "current_step": "Initialized",
    "status": "STARTED",
    "feedback": [],
    "revision_count": 0,
    "max_revisions": 2,
    "handoff_history": [],
    "review_history": [],
    "pitch_versions": [],
    "review_status": "PENDING_REVIEW",
    "average_score": 0.0
    }
    
    print("\nStarting multi-agent workflow...")

    # Execute complete workflow
    final_state = run_monitored(
    workflow,
    initial_state,
    config={
        "recursion_limit": 50
    }   
    )

    print("\n" + "=" * 60)
    print("FINAL QUALITY REPORT")
    print("=" * 60)

    print(
        "Review Status:",
        final_state["review_status"]
    )

    print(
        "Final Quality Score:",
        final_state["average_score"]
    )

    print(
        "Total Revisions:",
        final_state["revision_count"]
    )

    print("\nReview History:")

    for review in final_state["review_history"]:

        print(
            f"Version {review['version']} | "
            f"Score: {review['average_score']} | "
            f"Status: {review['review_status']}"
        )

    print("\n" + "=" * 60)
    print("AGENT COLLABORATION HISTORY")
    print("=" * 60)

    for index, handoff in enumerate(
        final_state.get("handoff_history", []),
        start=1
    ):

        print(
            f"\n{index}. "
            f"{handoff['source_agent']} → "
            f"{handoff['target_agent']}"
        )

        print("Status:", handoff["status"])

        print("Timestamp:", handoff["timestamp"])

        print("Information Shared:")

        for item in handoff["information_shared"]:
            print(f"  • {item}")

    # Extract results
    research = final_state["research_result"]

    funding = final_state["funding_result"]

    pitch = final_state["pitch_result"]

    # Display workflow summary
    print("\n" + "=" * 60)
    print("WORKFLOW EXECUTION SUMMARY")
    print("=" * 60)

    print("\nStatus:", final_state["status"])

    print("\nStartup Name:")
    print(pitch.startup_name)

    print("\nDomain:")
    print(research.domain)

    print("\nRecommended Startup Idea:")
    print(research.recommended_startup_idea)

    print("\nFunding Stage:")
    print(funding.recommended_funding_stage)

    print("\nRecommended Funding Programs:")

    for program in funding.funding_programs:
        print(f"  • {program.program_name}")

    print("\nElevator Pitch:")
    print(pitch.elevator_pitch)

    print("\nPitch Deck Outline:")

    for slide in pitch.slides:
        print(
            f"  {slide.slide_number}. {slide.title}"
        )

    print("\nGenerated Files:")

    print("  outputs/research_result.json")
    print("  outputs/funding_result.json")
    print("  outputs/pitch_result.json")

    print("\n" + "=" * 60)
    if final_state["status"] == "COMPLETED":

        print("\nWORKFLOW COMPLETED SUCCESSFULLY!")

    else:

        print("\nMANUAL REVIEW REQUIRED!")

    for item in final_state["feedback"]:
        print(f"  • {item}")
    
    print("=" * 60)


if __name__ == "__main__":
    main()