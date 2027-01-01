from pathlib import Path
from unittest.mock import patch

from models.research_model import ResearchResult
from models.funding_model import FundingResult
from models.pitch_model import PitchResult

from workflows.graph import build_workflow


def test_agent_handoff(tmp_path, monkeypatch):

    output = Path("outputs")

    research = ResearchResult.model_validate_json(
        (output / "research_result.json").read_text(
            encoding="utf-8"
        )
    )

    funding = FundingResult.model_validate_json(
        (output / "funding_result.json").read_text(
            encoding="utf-8"
        )
    )

    pitch = PitchResult.model_validate_json(
        (output / "pitch_result.json").read_text(
            encoding="utf-8"
        )
    )

    # Prevent overwriting existing output files
    monkeypatch.chdir(tmp_path)

    with (
        patch("workflows.nodes.ResearchAgent") as research_mock,
        patch("workflows.nodes.FundingAgent") as funding_mock,
        patch("workflows.nodes.PitchAgent") as pitch_mock
    ):

        research_mock.return_value.run.return_value = research

        funding_mock.return_value.run.return_value = funding

        pitch_mock.return_value.run.return_value = pitch

        workflow = build_workflow()

        result = workflow.invoke({
            "domain": research.domain,
            "handoff_history": []
        })

        # Verify actual data passed between agents
        funding_mock.return_value.run.assert_called_once_with(
            research_result=research
        )

        pitch_mock.return_value.run.assert_called_once_with(
            research_result=research,
            funding_result=funding
        )

        assert result["status"] == "COMPLETED"

        assert len(result["handoff_history"]) == 3

        assert Path("outputs/handoff_history.json").exists()

        print("\nAll agent handoff tests passed!")