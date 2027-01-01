import json

from pathlib import Path

from agents.research_agent import ResearchAgent
from agents.funding_agent import FundingAgent
from agents.pitch_agent import PitchAgent

from workflows import state
from workflows.state import WorkflowState
from workflows.validators import AgentValidator
from workflows.handoff import AgentHandoff
from memory.memory_service import MemoryService

def research_node(state: WorkflowState) -> dict:

    print("\n" + "=" * 60)
    print("STEP 1: RESEARCH AGENT")
    print("=" * 60)

    agent = ResearchAgent()

    memories = state.get("retrieved_memories", [])

    memory_context = "\n\n".join(
        item["document"][:2000]
        for item in memories
    )

    result = agent.run(
        domain=state["domain"],
        memory_context=memory_context
    )

    AgentValidator.validate_research(result)

    handoff = AgentHandoff.create(
        source_agent="Research Agent",
        target_agent="Funding Advisor",
        information_shared=[
            "Industry overview",
            "Market trends",
            "Customer problems",
            "Competitor analysis",
            "Recommended startup idea",
            "Business opportunities",
            "Business risks"
        ]
    )

    return {
        "research_result": result,
        "current_step": "Research Completed",
        "status": "IN_PROGRESS",
        "handoff_history": [handoff]
    }


def funding_node(state: WorkflowState) -> dict:

    print("\n" + "=" * 60)
    print("STEP 2: FUNDING ADVISOR")
    print("=" * 60)

    agent = FundingAgent()

    result = agent.run(
        research_result=state["research_result"]
    )

    AgentValidator.validate_funding(
        state["research_result"],
        result
    )

    research_handoff = AgentHandoff.create(
        source_agent="Research Agent",
        target_agent="Pitch Coach",
        information_shared=[
            "Market analysis",
            "Customer problems",
            "Competitors",
            "Unique value proposition",
            "Startup idea"
        ]
    )

    funding_handoff = AgentHandoff.create(
        source_agent="Funding Advisor",
        target_agent="Pitch Coach",
        information_shared=[
            "Funding programs",
            "Funding strategy",
            "Investor expectations",
            "Recommended use of funds",
            "Funding risks"
        ]
    )

    return {
        "funding_result": result,
        "current_step": "Funding Analysis Completed",
        "status": "IN_PROGRESS",
        "handoff_history": [
            research_handoff,
            funding_handoff
        ]
    }


def pitch_node(state: WorkflowState) -> dict:

    print("\n" + "=" * 60)
    print("STEP 3: PITCH COACH")
    print("=" * 60)

    agent = PitchAgent()

    result = agent.run(
        research_result=state["research_result"],
        funding_result=state["funding_result"]
    )

    AgentValidator.validate_pitch(
        state["research_result"],
        result
    )

    return {
        "pitch_result": result,
        "current_step": "Pitch Deck Completed",
        "status": "IN_PROGRESS"
    }


def save_results_node(state: WorkflowState) -> dict:

    print("\n" + "=" * 60)
    print("STEP 4: SAVING RESULTS")
    print("=" * 60)

    output_directory = Path("outputs")

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    results = {
        "research_result": state["research_result"],
        "funding_result": state["funding_result"],
        "pitch_result": state["pitch_result"]
    }

    for name, result in results.items():

        file_path = output_directory / f"{name}.json"

        file_path.write_text(
            result.model_dump_json(indent=4),
            encoding="utf-8"
        )

        print(f"Saved: {file_path}")

    # Save agent handoff history
    handoff_file = output_directory / "handoff_history.json"

    handoff_file.write_text(
        json.dumps(
            state.get("handoff_history", []),
            indent=4
        ),
        encoding="utf-8"
    )

    print(f"Saved: {handoff_file}")

        # Save review history
    review_file = output_directory / "review_history.json"

    review_file.write_text(
        json.dumps(
            state.get("review_history", []),
            indent=4
        ),
        encoding="utf-8"
    )

    print(f"Saved: {review_file}")

    # Save all pitch versions
    versions_file = output_directory / "pitch_versions.json"

    versions_file.write_text(
        json.dumps(
            state.get("pitch_versions", []),
            indent=4
        ),
        encoding="utf-8"
    )

    print(f"Saved: {versions_file}")

    # Save final quality report
    quality_report = {
        "review_status": state.get("review_status"),
        "average_score": state.get("average_score"),
        "revision_count": state.get("revision_count", 0),
        "remaining_feedback": state.get("feedback", [])
    }

    quality_file = output_directory / "quality_report.json"

    quality_file.write_text(
        json.dumps(quality_report, indent=4),
        encoding="utf-8"
    )

    print(f"Saved: {quality_file}")
    
    if state.get("review_status") == "MANUAL_REVIEW_REQUIRED":

        return {
            "current_step": "Awaiting Manual Review",
            "status": "MANUAL_REVIEW_REQUIRED"
        }

    return {
        "current_step": "Workflow Completed",
        "status": "COMPLETED"
    }

def retrieve_memory_node(state: WorkflowState) -> dict:

    print("\n[Memory] Searching previous knowledge...")

    if not state.get("memory_enabled", False):
        return {"retrieved_memories": []}

    memory = MemoryService()

    results = memory.retrieve_memory(
        founder_id=state["founder_id"],
        query=state["domain"],
        top_k=3
    )

    print(f"[Memory] Retrieved {len(results)} memories.")

    return {
        "retrieved_memories": results,
        "current_step": "Memory Retrieved"
    }


def save_memory_node(state: WorkflowState) -> dict:

    if not state.get("memory_enabled", False):
        return {}

    print("\n[Memory] Saving agent knowledge...")

    memory = MemoryService()

    agents = {
        "Research Agent": state["research_result"],
        "Funding Advisor": state["funding_result"],
        "Pitch Coach": state["pitch_result"]
    }

    for agent_name, result in agents.items():

        memory.save_memory(
            founder_id=state["founder_id"],
            agent_name=agent_name,
            domain=state["domain"],
            content=result.model_dump_json()
        )

    print("[Memory] All agent knowledge saved.")

    return {
        "current_step": "Memory Saved"
    }