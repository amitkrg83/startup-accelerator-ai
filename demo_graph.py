"""Fixed fictional case for a local UI rehearsal. No cloud calls."""

from typing import TypedDict
from types import SimpleNamespace as NS
from langgraph.graph import StateGraph, START, END
from monitoring import node_registrar, record_usage

DOMAIN = "Fintech · Payment reconciliation for community banks"


class DemoState(TypedDict, total=False):
    domain: str
    research_result: dict
    funding_result: dict
    pitch_result: dict
    research_review: object
    funding_review: object
    review_history: list
    revision_count: int
    max_revisions: int
    average_score: float
    review_status: str
    feedback: list
    status: str


def simulated_usage():
    record_usage(NS(usage=NS(prompt_tokens=220, completion_tokens=95)))


def research(s):
    simulated_usage()
    return {
        "research_result": dict(
            domain=DOMAIN,
            industry_overview="A community bank may receive payment files from several systems. Operations staff investigate differences between those files and the ledger.",
            market_trends=[
                "Instant payments extend processing beyond branch hours.",
                "Test whether banks need faster exception handling.",
            ],
            customer_problems=[
                "Reference numbers vary across files.",
                "Teams may investigate the same exception twice.",
            ],
            target_customers=[
                "Community bank operations leads",
                "Reconciliation analysts",
            ],
            competitors=[
                "Alternatives to benchmark include spreadsheet matching and built-in ledger rules."
            ],
            business_opportunities=[
                "Start with a read-only comparison of two exported files."
            ],
            recommended_startup_idea="Give analysts a single review queue for unmatched transactions.",
            unique_value_proposition="Show the evidence behind each proposed match while leaving approval with an analyst.",
            risks=[
                "False matches",
                "Integration lead time",
                "Access to sensitive records",
            ],
        )
    }


def funding(s):
    simulated_usage()
    return {
        "funding_result": dict(
            domain=DOMAIN,
            startup_idea=s["research_result"]["recommended_startup_idea"],
            recommended_funding_stage="Pre-seed · pilot first",
            funding_programs=[
                dict(
                    program_name=name,
                    funding_type=kind,
                    description=desc,
                    eligibility_criteria=check,
                    relevance_to_startup=reason,
                    application_process=action,
                    verification_required=True,
                )
                for name, kind, desc, check, reason, action in [
                    (
                        "FinTech Innovation Lab",
                        "Accelerator",
                        "Explore introductions to financial institutions.",
                        "Check regional cohort criteria.",
                        "Potential pilot partners.",
                        "Verify dates with the regional organizer.",
                    ),
                    (
                        "NSF America’s Seed Fund",
                        "Grant",
                        "Explore technical feasibility research.",
                        "Confirm that genuine technical R&D is necessary.",
                        "Only a potential fit for novel matching research.",
                        "Check the current project pitch guidance.",
                    ),
                    (
                        "Y Combinator",
                        "Equity accelerator",
                        "Explore early-stage investment.",
                        "Review current terms and requirements.",
                        "Could support repeatable product development.",
                        "Check the official application page.",
                    ),
                ]
            ],
            funding_strategy=["Recruit one pilot partner before seeking equity."],
            recommended_use_of_funds=[
                "Prototype matching rules",
                "Fund a security review",
            ],
            investor_expectations=["Compare time per case against a manual baseline."],
            funding_risks=["A grant may be unsuitable for routine integrations."],
            next_steps=["Prepare a demo with synthetic records."],
        )
    }


def deck(s):
    simulated_usage()
    r, f = s["research_result"], s["funding_result"]
    v = s["revision_count"]
    points = [
        (
            "One queue for unmatched payments",
            r["recommended_startup_idea"],
            "Show a sample analyst queue.",
        ),
        (
            "The investigation backlog",
            "Different references can hide a valid match.",
            "Walk through a transaction with two reference numbers.",
        ),
        (
            "Explain each match",
            r["unique_value_proposition"],
            "Show the attributes that agree and disagree.",
        ),
        (
            "First market",
            "Start with operations teams at community banks.",
            "Estimate reachable banks using a verified directory.",
        ),
        (
            "How it works",
            "Compare two read-only exports and flag uncertain pairs.",
            "Map both files to a shared transaction schema.",
        ),
        (
            "Pricing hypothesis",
            "Test a monthly fee per bank.",
            "Ask how the team budgets for current reconciliation tools.",
        ),
        (
            "What changes",
            "Benchmark the queue against spreadsheets and ledger rules.",
            "Run each method on the same synthetic batch.",
        ),
        (
            "First customers",
            "Recruit a design partner through banking associations.",
            "Identify an operations sponsor and a technical owner.",
        ),
        (
            "Pilot design",
            "Measure median minutes per exception and false matches against manual review."
            if v
            else "Ask analysts for pilot feedback.",
            "Use identical cases for the two methods.",
        ),
        (
            "Team",
            "Identify leads for payment operations, engineering and security.",
            "Add only verified founder credentials.",
        ),
        (
            "Funding strategy",
            f["funding_strategy"][0],
            "Verify accelerator terms before applying.",
        ),
        (
            "The ask",
            "Seek a pilot sponsor and access to synthetic test files.",
            "Agree on success criteria before launch.",
        ),
    ]
    return {
        "pitch_result": dict(
            startup_name="LedgerPair",
            domain=DOMAIN,
            tagline="One queue for unmatched payments",
            elevator_pitch="LedgerPair helps bank analysts investigate unmatched payments by showing why two records might belong together. The analyst makes the final call.",
            slides=[
                dict(
                    slide_number=i,
                    title=t,
                    key_points=[p],
                    speaker_notes=n,
                    suggested_visual=vis,
                )
                for i, ((t, p, n), vis) in enumerate(
                    zip(
                        points,
                        [
                            "Queue mockup",
                            "Two payment records",
                            "Match evidence panel",
                            "Target account map",
                            "Data flow",
                            "Pricing options",
                            "Comparison table",
                            "Pilot funnel",
                            "Baseline scorecard",
                            "Role chart",
                            "Milestone budget",
                            "Pilot timeline",
                        ],
                    ),
                    1,
                )
            ],
            investor_questions=[
                "How do you detect false matches?",
                "Who authorizes a match?",
                "What will a pilot cost?",
                "How long does integration take?",
                "Who owns the budget?",
            ],
            closing_statement="Bring one difficult batch of synthetic payments to a pilot workshop.",
        ),
        "revision_count": v,
    }


def review(s, name):
    simulated_usage()
    passed = (
        name == "funding"
        or "minutes" in s["pitch_result"]["slides"][8]["key_points"][0]
    )
    issues = (
        []
        if passed
        else ["Slide 9 needs a measurable pilot outcome and a manual baseline."]
    )
    return {
        name + "_review": NS(
            reviewer=name.title(),
            approved=passed,
            score=88 if passed else 72,
            issues=issues,
            recommendations=issues,
            strengths=["Clear target buyer"],
            review_summary="Accepted" if passed else issues[0],
        )
    }


def evaluate(s):
    a, b = s["research_review"], s["funding_review"]
    score = (a.score + b.score) / 2
    decision = "APPROVED" if a.approved and b.approved else "REVISION_REQUIRED"
    item = dict(
        version=s["revision_count"] + 1,
        research_review=vars(a),
        funding_review=vars(b),
        review_status=decision,
        average_score=score,
        feedback=a.issues + b.issues,
    )
    return {
        **{k: item[k] for k in ("average_score", "review_status", "feedback")},
        "review_history": s.get("review_history", []) + [item],
    }


def build_demo():
    g = StateGraph(DemoState)
    add = node_registrar(g)
    add("research_agent", research)
    add("funding_advisor", funding)
    add("pitch_coach", deck)
    add("research_peer_review", lambda s: review(s, "research"))
    add("funding_peer_review", lambda s: review(s, "funding"))
    add("evaluate_review", evaluate)
    add(
        "refine_pitch", lambda s: deck({**s, "revision_count": s["revision_count"] + 1})
    )
    add("save_results", lambda s: {"status": "COMPLETED"})
    add(
        "manual_review",
        lambda s: {
            "status": "MANUAL_REVIEW_REQUIRED",
            "review_status": "MANUAL_REVIEW_REQUIRED",
        },
    )
    path = [
        START,
        "research_agent",
        "funding_advisor",
        "pitch_coach",
        "research_peer_review",
        "funding_peer_review",
        "evaluate_review",
    ]
    for x, y in zip(path, path[1:]):
        g.add_edge(x, y)
    g.add_conditional_edges(
        "evaluate_review",
        lambda s: (
            "save_results"
            if s["review_status"] == "APPROVED"
            else "refine_pitch"
            if s["revision_count"] < s["max_revisions"]
            else "manual_review"
        ),
    )
    g.add_edge("refine_pitch", "research_peer_review")
    g.add_edge("manual_review", END)
    g.add_edge("save_results", END)
    return g.compile()
