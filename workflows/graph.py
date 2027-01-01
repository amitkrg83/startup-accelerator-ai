from langgraph.graph import StateGraph, START, END

from workflows.state import WorkflowState

from workflows.nodes import (
    retrieve_memory_node,
    research_node,
    funding_node,
    pitch_node,
    save_memory_node,
    save_results_node
)

from workflows.review_nodes import (
    research_review_node,
    funding_review_node,
    evaluate_review_node,
    refine_pitch_node,
    manual_review_node,
    route_after_review
)
from monitoring import node_registrar

def build_workflow():

    workflow = StateGraph(WorkflowState)

    register = node_registrar(workflow)

    register(
        "retrieve_memory",
        retrieve_memory_node
    )

    register(
        "research_agent",
        research_node
    )

    register(
        "funding_advisor",
        funding_node
    )

    register(
        "pitch_coach",
        pitch_node
    )

    register(
        "research_peer_review",
        research_review_node
    )

    register(
        "funding_peer_review",
        funding_review_node
    )

    register(
        "evaluate_review",
        evaluate_review_node
    )

    register(
        "refine_pitch",
        refine_pitch_node
    )

    register(
        "manual_review",
        manual_review_node
    )

    register(
        "save_memory",
        save_memory_node
    )

    register(
        "save_results",
        save_results_node
    )

    # Initial workflow
    workflow.add_edge(
        START,
        "retrieve_memory"
    )

    workflow.add_edge(
        "retrieve_memory",
        "research_agent"
    )

    workflow.add_edge(
        "research_agent",
        "funding_advisor"
    )

    workflow.add_edge(
        "funding_advisor",
        "pitch_coach"
    )

    # Peer review workflow
    workflow.add_edge(
        "pitch_coach",
        "research_peer_review"
    )

    workflow.add_edge(
        "research_peer_review",
        "funding_peer_review"
    )

    workflow.add_edge(
        "funding_peer_review",
        "evaluate_review"
    )

    # Conditional routing
    workflow.add_conditional_edges(
        "evaluate_review",
        route_after_review,
        {
            "approved": "save_memory",
            "revise": "refine_pitch",
            "manual_review": "manual_review"
        }
    )

    # Feedback loop
    workflow.add_edge(
        "refine_pitch",
        "research_peer_review"
    )

    # Approved results
    workflow.add_edge(
        "save_memory",
        "save_results"
    )

    # Unapproved results bypass vector memory
    workflow.add_edge(
        "manual_review",
        "save_results"
    )

    workflow.add_edge(
        "save_results",
        END
    )

    return workflow.compile()