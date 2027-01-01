from workflows.graph import build_workflow


def test_workflow():

    workflow = build_workflow()

    initial_state = {
        "domain": (
            "Fintech - AI-powered payment "
            "reconciliation for banks"
        ),
        "status": "STARTED",
        "current_step": "Initialized",
        "feedback": [],
        "revision_count": 0
    }

    result = workflow.invoke(initial_state)

    # Validate workflow
    assert result["status"] == "COMPLETED"

    # Validate Research Agent
    assert result["research_result"] is not None

    assert len(
        result["research_result"].market_trends
    ) >= 3

    # Validate Funding Advisor
    assert result["funding_result"] is not None

    assert len(
        result["funding_result"].funding_programs
    ) >= 3

    # Validate Pitch Coach
    assert result["pitch_result"] is not None

    assert len(
        result["pitch_result"].slides
    ) == 12

    assert len(
        result["pitch_result"].investor_questions
    ) >= 5

    print("\nAll workflow validations passed!")


if __name__ == "__main__":
    test_workflow()