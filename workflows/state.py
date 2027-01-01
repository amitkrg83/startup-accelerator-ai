from typing import TypedDict, NotRequired, Annotated
from operator import add

from models.research_model import ResearchResult
from models.funding_model import FundingResult
from models.pitch_model import PitchResult
from models.review_model import ReviewResult


class WorkflowState(TypedDict):

    domain: str

    research_result: NotRequired[ResearchResult]

    funding_result: NotRequired[FundingResult]

    pitch_result: NotRequired[PitchResult]

    current_step: NotRequired[str]

    status: NotRequired[str]

    feedback: NotRequired[list[str]]

    revision_count: NotRequired[int]

    handoff_history: NotRequired[
        Annotated[list[dict], add]
    ]

    founder_id: NotRequired[str]

    memory_enabled: NotRequired[bool]

    retrieved_memories: NotRequired[list[dict]]

    research_review: NotRequired[ReviewResult]

    funding_review: NotRequired[ReviewResult]

    review_history: NotRequired[
        Annotated[list[dict], add]
    ]

    max_revisions: NotRequired[int]

    review_status: NotRequired[str]

    average_score: NotRequired[float]

    pitch_versions: NotRequired[
        Annotated[list[dict], add]
    ]