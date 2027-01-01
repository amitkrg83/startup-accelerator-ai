"""Local tracing for the sequential startup accelerator graph. No external telemetry."""
import json
from collections import defaultdict
from contextvars import ContextVar
from datetime import datetime, timezone
from functools import wraps
from html import escape
from pathlib import Path
from time import perf_counter
from uuid import uuid4

_run = ContextVar("accelerator_run", default=None)
_step = ContextVar("accelerator_step", default=None)
FIELDS = ("chat_input", "chat_output", "embedding", "missing_usage")
LABELS = {
    "research_agent": "Research Agent", "funding_advisor": "Funding Advisor",
    "pitch_coach": "Pitch Coach", "refine_pitch": "Pitch Coach",
    "research_peer_review": "Research Agent", "funding_peer_review": "Funding Advisor",
    "retrieve_memory": "Memory", "save_memory": "Memory",
    "evaluate_review": "Review decision", "manual_review": "Manual review",
    "save_results": "File export"
}


def _now():
    return datetime.now(timezone.utc).isoformat()


def _elapsed(start):
    return round((perf_counter() - start) * 1000, 2)


def record_usage(response, kind="chat"):
    """Call once per successful SDK response, before parsing model output."""
    step = _step.get()
    if step is None:
        return
    usage = getattr(response, "usage", None)
    step["responses"] += 1
    if usage is None:
        step["missing_usage"] += 1
        return
    if kind == "embedding":
        step["embedding"] += usage.total_tokens
    else:
        step["chat_input"] += usage.prompt_tokens
        step["chat_output"] += usage.completion_tokens


def _emit(run, event):
    event.update(run_id=run["id"], time=_now())
    with (run["dir"] / "trace.jsonl").open("a", encoding="utf-8") as out:
        print(json.dumps(event, ensure_ascii=False), file=out)


def _details(update):
    details = {}
    for key in ("review_status", "average_score", "revision_count", "status"):
        if key in update:
            details[key] = update[key]
    for key in ("research_review", "funding_review"):
        if key in update:
            review = update[key]
            details.update(score=review.score, approved=review.approved,
                           issues=len(review.issues))
    if "feedback" in update:
        details["feedback_items"] = len(update["feedback"])
    if "retrieved_memories" in update:
        details["matches"] = len(update["retrieved_memories"])
    if "handoff_history" in update:
        details["handoffs"] = [
            f"{h['source_agent']} → {h['target_agent']}"
            for h in update["handoff_history"]
        ]
    return details


def _tracked(name, fn):
    @wraps(fn)
    def invoke(state):
        run = _run.get()
        if run is None:
            return fn(state)
        step = dict.fromkeys(FIELDS, 0)
        step.update(node=name, agent=LABELS.get(name, name), responses=0,
                    version=state.get("revision_count", 0) + 1,
                    number=len(run["steps"]) + 1, details={})
        _emit(run, dict(event="started", node=name, number=step["number"]))
        token = _step.set(step)
        start = perf_counter()
        try:
            update = fn(state)
            step["details"] = _details(update)
            step["version"] = update.get("revision_count", state.get("revision_count", 0)) + 1
            step["event"] = "finished"
            return update
        except Exception as exc:
            step.update(event="failed", error=type(exc).__name__)
            raise
        finally:
            _step.reset(token)
            step["ms"] = _elapsed(start)
            step["tokens"] = sum(step[k] for k in FIELDS[:3])
            run["steps"].append(step)
            _emit(run, step)
    return invoke


def node_registrar(graph):
    """Use register(name, fn) for every two-argument add_node in graph.py."""
    def register(name, fn):
        return graph.add_node(name, _tracked(name, fn))
    return register


def _summary(run, status, elapsed):
    fields = (*FIELDS, "responses", "tokens", "ms", "executions", "failures")
    groups = defaultdict(lambda: dict.fromkeys(fields, 0))
    for step in run["steps"]:
        g = groups[step["agent"]]
        for field in fields:
            g[field] += step.get(field, 0)
        g["executions"] += 1
        g["failures"] += int(step["event"] == "failed")
    totals = {f: sum(g[f] for g in groups.values()) for f in fields}
    for g in groups.values():
        g["ms"] = round(g["ms"], 2)
        g["average_ms"] = round(g["ms"] / g["executions"], 2)
    return dict(run_id=run["id"], status=status, elapsed_ms=elapsed,
                totals=totals, agents=dict(groups), error=run.get("error"))


def _html(summary, steps):
    t = summary["totals"]
    def safe(value):
        return escape(str(value))
    css = """
    body{margin:auto;max-width:1100px;padding:4vw;background:#f4f6fa;color:#182c44;
    font:16px/1.5 system-ui}h1{letter-spacing:-1px;margin:8px 0}h2{margin-top:32px}
    small{color:#425b73}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
    article,details,div{background:white;border-radius:10px;padding:14px}strong{font-size:24px;display:block}
    article{border-top:4px solid #00796c}div{overflow:auto}table{width:100%;border-collapse:collapse}
    th,td{text-align:right;white-space:nowrap;padding:9px;border-bottom:1px solid #e2e8f0}
    th:first-child,td:first-child{text-align:left}details{margin:7px 0}summary{cursor:pointer}
    .bar{display:block;height:6px;background:#087d78;border-radius:4px;margin:8px 0}
    .failed{border-left:5px solid #b83229}pre{white-space:pre-wrap;overflow-wrap:anywhere}
    """
    html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Accelerator execution report</title><style>{css}</style><body>
    <small>STARTUP ACCELERATOR / {safe(summary['run_id'])}</small>
    <h1>Workflow · {safe(summary['status'])}</h1><section>"""
    for label, value in [("Elapsed", f"{summary['elapsed_ms']/1000:.2f} s"),
                         ("Chat input", t["chat_input"]), ("Chat output", t["chat_output"]),
                         ("Embedding", t["embedding"]), ("Reported tokens", t["tokens"])]:
        html += f"<article>{label}<strong>{value}</strong></article>"
    html += "</section>"
    if summary["error"]:
        html += f"<p>Run error · {safe(summary['error'])}</p>"
    if t["missing_usage"]:
        html += f"<p>Partial totals · {t['missing_usage']} responses lacked token usage.</p>"
    html += """<h2>Agent performance</h2><div><table><thead><tr><th>Agent or task</th>
    <th>Steps</th><th>Responses</th><th>Input</th><th>Output</th><th>Embedding</th>
    <th>Avg ms / step</th><th>Failed</th></tr></thead><tbody>"""
    for name, stats in summary["agents"].items():
        html += f"<tr><td>{safe(name)}</td>"
        for k in ("executions","responses","chat_input","chat_output","embedding","average_ms","failures"):
            html += f"<td>{stats[k]}</td>"
        html += "</tr>"
    html += """</tbody></table></div><h2>Execution trace</h2>
    <p>Bars compare step durations. Expand a step for review decisions, handoffs and token counts.</p>"""
    peak = max([1] + [s["ms"] for s in steps])
    for s in steps:
        title = s["node"].replace("_"," ").title()
        info = s["details"]
        note = info.get("review_status", s.get("error",""))
        if "score" in info:
            note = f"{info['score']}/100 · " + ("approved" if info["approved"] else "changes requested")
        html += f"""<details class="{s['event']}"><summary>{s['number']:02} &nbsp;
        <b>{safe(title)}</b> · v{s['version']} · {s['ms']} ms · {s['tokens']} tokens
        {safe(note)}<span class="bar" style="width:{max(.5,100*s['ms']/peak):.2f}%"></span></summary>
        <pre>{safe(json.dumps(s,indent=2,ensure_ascii=False))}</pre></details>"""
    return html + "</body></html>"


def run_monitored(workflow, initial_state, *, config=None, root="logs"):
    run_id = uuid4().hex
    folder = Path(root) / run_id
    folder.mkdir(parents=True, exist_ok=False)
    run = {"id": run_id, "dir": folder, "steps": []}
    status = "FAILED"
    token = _run.set(run)
    start = perf_counter()
    try:
        _emit(run, {"event": "run_started"})
        final = workflow.invoke(initial_state, config=config or {"recursion_limit": 50})
        status = final.get("status", "FINISHED")
        return final
    except Exception as exc:
        run["error"] = type(exc).__name__
        raise
    finally:
        _run.reset(token)
        summary = _summary(run, status, _elapsed(start))
        _emit(run, {"event":"run_finished", "status":status, "error":run.get("error")})
        (folder / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        report = folder / "report.html"
        report.write_text(_html(summary, run["steps"]), encoding="utf-8")
        print(f"\n[Monitor] {status} · {summary['totals']['tokens']} reported tokens")
        print("[Monitor] Open", report.resolve())
