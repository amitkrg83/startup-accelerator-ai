from agents.peer_reviewer import PeerReviewer
from agents.pitch_agent import PitchAgent

from workflows.state import WorkflowState
from workflows.validators import AgentValidator


# Research Agent reviews the pitch
def research_review_node(state: WorkflowState) -> dict:

    print("\n" + "=" * 60)
    print("RESEARCH PEER REVIEW")
    print("=" * 60)

    reviewer = PeerReviewer()

    result = reviewer.review(
        reviewer="Research Agent",
        source_data=state["research_result"],
        pitch=state["pitch_result"]
    )

    return {
        "research_review": result,
        "current_step": "Research Review Completed"
    }


# Funding Advisor reviews the pitch
def funding_review_node(state: WorkflowState) -> dict:

    print("\n" + "=" * 60)
    print("FUNDING PEER REVIEW")
    print("=" * 60)

    reviewer = PeerReviewer()

    result = reviewer.review(
        reviewer="Funding Advisor",
        source_data=state["funding_result"],
        pitch=state["pitch_result"]
    )

    return {
        "funding_review": result,
        "current_step": "Funding Review Completed"
    }


# Combine both reviews
def evaluate_review_node(state: WorkflowState) -> dict:

    research = state["research_review"]

    funding = state["funding_review"]

    average_score = (
        research.score + funding.score
    ) / 2

    approved = (
        research.approved
        and funding.approved
    )

    feedback = []

    for review in [research, funding]:

        if not review.approved:

            items = (
                review.issues
                + review.recommendations
            )

            if not items:
                items = [review.review_summary]

            for item in items:
                feedback.append(
                    f"{review.reviewer}: {item}"
                )

    revision = state.get("revision_count", 0)

    review_status = (
        "APPROVED"
        if approved
        else "REVISION_REQUIRED"
    )

    review_record = {
        "version": revision + 1,
        "research_review": research.model_dump(),
        "funding_review": funding.model_dump(),
        "average_score": average_score,
        "review_status": review_status,
        "feedback": feedback
    }

    print("\n" + "=" * 60)
    print("PEER REVIEW SUMMARY")
    print("=" * 60)

    print("Pitch Version:", revision + 1)
    print("Research Score:", research.score)
    print("Funding Score:", funding.score)
    print("Average Score:", average_score)
    print("Decision:", review_status)

    for item in feedback:
        print(f"  • {item}")

    return {
        "average_score": average_score,
        "feedback": feedback,
        "review_status": review_status,
        "review_history": [review_record],
        "pitch_versions": [
            {
                "version": revision + 1,
                "pitch": state["pitch_result"].model_dump()
            }
        ]
    }


# LangGraph conditional routing
def route_after_review(state: WorkflowState) -> str:

    if state["review_status"] == "APPROVED":

        print("\n[Router] Pitch approved.")

        return "approved"

    if (
        state.get("revision_count", 0)
        >= state.get("max_revisions", 2)
    ):

        print("\n[Router] Revision limit reached.")

        return "manual_review"

    print("\n[Router] Sending pitch for refinement.")

    return "revise"


# Pitch Coach applies peer feedback
def refine_pitch_node(state: WorkflowState) -> dict:

    revision = state.get("revision_count", 0) + 1

    print("\n" + "=" * 60)
    print(f"AUTOMATIC PITCH REVISION {revision}")
    print("=" * 60)

    agent = PitchAgent()

    result = agent.refine(
        research_result=state["research_result"],
        funding_result=state["funding_result"],
        previous_pitch=state["pitch_result"],
        feedback=state["feedback"]
    )

    AgentValidator.validate_pitch(
        state["research_result"],
        result
    )

    return {
        "pitch_result": result,
        "revision_count": revision,
        "current_step": "Pitch Refined",
        "review_status": "PENDING_REVIEW"
    }


# Handle unresolved review issues
def manual_review_node(state: WorkflowState) -> dict:

    print("\nManual review required.")

    return {
        "review_status": "MANUAL_REVIEW_REQUIRED",
        "status": "MANUAL_REVIEW_REQUIRED",
        "current_step": "Awaiting Manual Review"
    }