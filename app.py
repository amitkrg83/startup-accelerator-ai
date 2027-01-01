"""Local, single-user Streamlit interface for the Step 10 workflow."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
import streamlit as st
from monitoring import run_monitored
from demo_graph import build_demo, DOMAIN

st.set_page_config(page_title="Founder desk", page_icon="◈", layout="wide")
st.markdown(
    """<style>
.block-container{max-width:1250px;padding-top:3rem}

[data-testid="stMetricValue"]{font-weight:600;letter-spacing:-1px}
.hero{background:#103748;color:#fff;border-radius:18px;padding:28px 30px;margin-bottom:20px}
.hero small{color:#85e4c7;letter-spacing:3px;font-weight:700}
.hero h1{color:white;font-family:Georgia,serif;font-weight:400;font-size:2.65rem;padding:10px 0}
.hero p{color:#d9e9ef;margin:0;max-width:770px}
</style>""",
    unsafe_allow_html=True,
)


def plain(obj):
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    if isinstance(obj, dict):
        return {k: plain(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [plain(v) for v in obj]
    if hasattr(obj, "__dict__"):
        return plain(vars(obj))
    return obj


def events(root):
    file = next(root.glob("*/trace.jsonl"), None)
    if not file:
        return []
    rows = []
    for line in file.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # A worker may still be writing its last line.
    return rows


def generate(is_demo, initial):
    if is_demo:
        graph = build_demo()
    else:
        from workflows.graph import build_workflow

        graph = build_workflow()
    root = Path("logs") / "ui" / uuid4().hex
    st.session_state.log_root = str(root)
    with st.status("Running workflow…", expanded=True) as status:
        slot = st.empty()
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(run_monitored, graph, initial, root=root)
            while not future.done():
                started = [e for e in events(root) if e["event"] == "started"]
                if started:
                    last = started[-1]
                    slot.text(
                        f"Step {last['number']}  ·  {last['node'].replace('_', ' ').title()}"
                    )
                time.sleep(0.25)
            result = plain(future.result())
        rows = events(root)
        slot.text(
            "  →  ".join(
                e["node"].replace("_", " ") for e in rows if e["event"] == "finished"
            )
        )
        status.update(label="Run finished", state="complete", expanded=False)
    folder = next(root.glob("*/metrics.json")).parent
    if is_demo:
        report = folder / "report.html"
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                "STARTUP ACCELERATOR /", "SIMULATED DEMO /"
            ),
            encoding="utf-8",
        )
    return result, folder, rows, is_demo


def outline(r, demo):
    p = r["pitch_result"]
    lines = [
        "# " + p["startup_name"],
        "Simulated demo" if demo else "AI draft · verify all claims",
        r["review_status"],
        p["tagline"],
        p["elevator_pitch"],
    ]
    for x in p["slides"]:
        lines.extend(
            [
                f"## {x['slide_number']}. {x['title']}",
                "\n".join("- " + k for k in x["key_points"]),
                "**Speaker notes**  " + x["speaker_notes"],
                "**Visual**  " + x["suggested_visual"],
            ]
        )
    lines += ["## Investor questions", *p["investor_questions"], p["closing_statement"]]
    return "\n\n".join(lines)


def bundle(r, folder, md, demo):
    buf = BytesIO()
    with ZipFile(buf, "w", ZIP_DEFLATED) as z:
        z.writestr("pitch.md", md)
        z.writestr(
            "run.json",
            json.dumps({"simulated": demo, "state": r}, ensure_ascii=False, indent=2),
        )
        for name in ["metrics.json", "report.html", "trace.jsonl"]:
            z.write(folder / name, name)
    return buf.getvalue()


def bullets(items):
    for x in items:
        st.text("•  " + x)


with st.sidebar:
    st.header("Founder desk")
    mode = st.radio("Run mode", ["Offline demo", "Azure workflow"])
    demo = mode == "Offline demo"
    if demo:
        st.caption("Fixed fintech example. Data, scores and token usage are simulated.")
    else:
        st.warning(
            "Local single-user mode. Azure requests incur charges. Existing Step 9 outputs will be overwritten."
        )
    with st.form("brief"):
        domain = st.text_area(
            "Startup domain",
            value=DOMAIN if demo else "",
            disabled=demo,
            key="demo_domain" if demo else "live_domain",
            placeholder="Describe a customer and a problem.",
        )
        if not demo:
            founder = st.text_input("Local founder ID", value="founder_001").strip()
            memory = st.checkbox("Use ChromaDB memory", value=False)
        else:
            founder, memory = "demo", False
        limit = st.select_slider("Maximum revisions", [0, 1, 2], value=2)
        go = st.form_submit_button(
            "Run demo" if demo else "Generate pitch", type="primary", width="stretch"
        )
    st.caption(
        "Use synthetic data. A founder ID filters memory and does not authenticate a user."
    )

st.markdown(
    """<div class="hero"><small>STARTUP ACCELERATOR</small>
<h1>From idea to investor pitch</h1>
<p>Research the market, review funding options and refine a 12-slide pitch with specialist feedback.</p></div>""",
    unsafe_allow_html=True,
)
if go:
    st.session_state.pop("run_data", None)
    st.session_state.pop("log_root", None)
    if not domain.strip() or not founder:
        st.error("Enter a domain and a founder ID.")
        st.stop()
    initial = dict(
        domain=domain.strip(),
        founder_id=founder,
        memory_enabled=memory,
        retrieved_memories=[],
        current_step="Initialized",
        status="STARTED",
        feedback=[],
        revision_count=0,
        max_revisions=limit,
        handoff_history=[],
        review_history=[],
        pitch_versions=[],
        review_status="PENDING_REVIEW",
        average_score=0.0,
    )
    try:
        st.session_state.run_data = generate(demo, initial)
    except Exception as exc:
        st.error(
            f"Workflow stopped · {type(exc).__name__}. Check the project files, .env settings and model output."
        )
        if "log_root" in st.session_state:
            path = next(Path(st.session_state.log_root).glob("*/report.html"), None)
            if path:
                st.download_button(
                    "Download failure report",
                    path.read_bytes(),
                    "failure.html",
                    "text/html",
                )
        st.stop()

if "run_data" not in st.session_state or st.session_state.run_data[3] != demo:
    st.subheader("Your three specialists")
    for col, (name, task) in zip(
        st.columns(3),
        [
            (
                "01   Research Agent",
                "Identify potential buyers, problems and alternatives.",
            ),
            (
                "02   Funding Advisor",
                "Shortlist programs and flag eligibility questions.",
            ),
            (
                "03   Pitch Coach",
                "Draft slides and apply feedback from both reviewers.",
            ),
        ],
    ):
        with col.container(border=True):
            st.markdown("**" + name + "**")
            st.write(task)
    st.info(
        "Choose Run demo in the sidebar to explore the fintech case."
        if demo
        else "Enter a domain in the sidebar and select Generate pitch."
    )
    st.stop()

r, folder, rows, is_demo = st.session_state.run_data
p = r["pitch_result"]
f = r["funding_result"]
metrics = json.loads((folder / "metrics.json").read_text())
st.caption(("SIMULATED DEMO  /  " if is_demo else "AZURE  /  ") + r["domain"])
st.subheader(p["startup_name"])
st.text(p["elevator_pitch"])
if r["review_status"] != "APPROVED":
    st.warning(
        "Manual review required. Resolve the outstanding feedback before sharing."
    )
    bullets(r["feedback"])
else:
    st.success(
        "Both reviewers approved this draft. Verify claims and funding eligibility before sharing."
    )
for col, (label, value) in zip(
    st.columns(4),
    [
        ("Peer score", f"{r['average_score']:g} / 100"),
        ("Revisions", r["revision_count"]),
        ("Reported tokens", f"{metrics['totals']['tokens']:,}"),
        ("Elapsed", f"{metrics['elapsed_ms'] / 1000:.2f} s"),
    ],
):
    col.metric(label, value)
deck, research, funding, reviews, trace, downloads = st.tabs(
    ["Pitch deck", "Research", "Funding", "Peer review", "Execution", "Downloads"]
)
with deck:
    slides = p["slides"]
    index = st.selectbox(
        "Select slide",
        range(len(slides)),
        format_func=lambda i: f"{i + 1:02}   {slides[i]['title']}",
        key=folder.name,
    )
    x = slides[index]
    with st.container(border=True):
        st.caption(f"SLIDE {index + 1:02}   /   {len(slides)}")
        st.subheader(x["title"])
        bullets(x["key_points"])
        st.divider()
        st.markdown("**Speaker notes**")
        st.text(x["speaker_notes"])
        st.markdown("**Suggested visual**")
        st.text(x["suggested_visual"])
    with st.expander("All slide titles"):
        for slide in slides:
            st.text(f"{slide['slide_number']:02}   {slide['title']}")
    with st.expander("Investor questions"):
        bullets(p["investor_questions"])
    st.text(p["closing_statement"])
with research:
    for k, v in r["research_result"].items():
        if k == "domain":
            continue
        st.subheader(k.replace("_", " ").title())
        if isinstance(v, list):
            bullets(v)
        else:
            st.text(v)
with funding:
    st.subheader(f["recommended_funding_stage"])
    st.caption(
        "Candidates only. Confirm dates, eligibility and terms with each provider."
    )
    for program in f["funding_programs"]:
        with st.expander(program["program_name"] + " · " + program["funding_type"]):
            for k in [
                "description",
                "eligibility_criteria",
                "relevance_to_startup",
                "application_process",
            ]:
                st.markdown("**" + k.replace("_", " ").title() + "**")
                st.text(program[k])
    for k, v in f.items():
        if isinstance(v, list) and k != "funding_programs":
            st.subheader(k.replace("_", " ").title())
            bullets(v)
with reviews:
    for item in r["review_history"]:
        with st.container(border=True):
            st.subheader(
                f"Version {item['version']} · {item['review_status'].replace('_', ' ').title()}"
            )
            for col, key in zip(st.columns(2), ["research_review", "funding_review"]):
                review = item[key]
                with col:
                    st.metric(key.replace("_", " ").title(), f"{review['score']} / 100")
                    st.text(review["review_summary"])
                    bullets(review.get("recommendations", []))
            if item["feedback"]:
                st.markdown("**Changes requested**")
                bullets(item["feedback"])
with trace:
    st.caption(
        "Simulated usage" if demo else "Usage reported by instrumented Azure responses"
    )
    if metrics["totals"]["missing_usage"]:
        st.warning("Some responses lacked token usage. Totals are incomplete.")
    steps = [
        dict(
            Step=e["number"],
            Task=e["node"].replace("_", " ").title(),
            Version=e["version"],
            Tokens=e["tokens"],
            Milliseconds=e["ms"],
        )
        for e in rows
        if e["event"] == "finished"
    ]
    if steps:
        st.dataframe(steps, hide_index=True, width="stretch")
    else:
        st.warning("No steps recorded. Check the Step 10 node registration.")
    st.subheader("Agent totals")
    st.dataframe(
        [
            {
                "Agent": k,
                "Input": v["chat_input"],
                "Output": v["chat_output"],
                "Embedding": v["embedding"],
                "Avg ms": v["average_ms"],
            }
            for k, v in metrics["agents"].items()
        ],
        hide_index=True,
        width="stretch",
    )
    st.caption(f"Run ID · {folder.name}")
with downloads:
    md = outline(r, demo)
    prefix = "demo" if demo else "accelerator"
    st.download_button(
        "Pitch outline · Markdown",
        md,
        prefix + "_pitch.md",
        "text/markdown",
        on_click="ignore",
    )
    st.download_button(
        "Execution report · HTML",
        (folder / "report.html").read_bytes(),
        prefix + "_report.html",
        "text/html",
        on_click="ignore",
    )
    st.caption(
        "The ZIP includes research, funding, pitch versions when available, feedback, metrics, trace and any retrieved memories. Review before sharing."
    )
    st.download_button(
        "Full run · ZIP",
        bundle(r, folder, md, demo),
        prefix + "_run.zip",
        "application/zip",
        on_click="ignore",
    )
