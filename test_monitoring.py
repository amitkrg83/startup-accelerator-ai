import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from monitoring import node_registrar, record_usage, run_monitored


class State(TypedDict, total=False):
    revision_count: int
    status: str
    review_status: str
    retrieved_memories: list


def demo(fail=False):
    def retrieve(state):
        record_usage(NS(usage=NS(total_tokens=18)), "embedding")
        return {"retrieved_memories": ["PRIVATE SOURCE"]}
    def review(state):
        record_usage(NS(usage=NS(prompt_tokens=100, completion_tokens=30)))
        if fail:
            raise ValueError("PRIVATE FAILURE")
        return {"review_status": "APPROVED" if state["revision_count"] else "REVISION_REQUIRED"}
    def refine(state):
        record_usage(NS(usage=NS(prompt_tokens=200, completion_tokens=110)))
        return {"revision_count": 1}
    graph = StateGraph(State)
    register = node_registrar(graph)
    register("retrieve_memory", retrieve)
    register("research_peer_review", review)
    register("refine_pitch", refine)
    register("save_results", lambda state: {"status":"COMPLETED"})
    graph.add_edge(START,"retrieve_memory")
    graph.add_edge("retrieve_memory","research_peer_review")
    graph.add_conditional_edges("research_peer_review",lambda s:
        "refine_pitch" if s["review_status"] == "REVISION_REQUIRED" else "save_results")
    graph.add_edge("refine_pitch","research_peer_review")
    graph.add_edge("save_results",END)
    return graph.compile()


class Tests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def read(self):
        folder, = self.root.iterdir()
        for path in folder.iterdir():
            self.assertNotIn("PRIVATE",path.read_text(encoding="utf-8"))
        self.assertIn("Execution trace",(folder/"report.html").read_text(encoding="utf-8"))
        self.events = [json.loads(x) for x in (folder/"trace.jsonl").read_text().splitlines()]
        return json.loads((folder/"metrics.json").read_text())

    def test_revision(self):
        final = run_monitored(demo(), {"revision_count":0},root=self.root)
        self.assertEqual(final["status"],"COMPLETED")
        metrics = self.read()
        self.assertEqual(metrics["totals"]["tokens"],588)
        self.assertEqual(metrics["agents"]["Research Agent"]["executions"],2)
        self.assertEqual(metrics["totals"]["embedding"],18)
        self.assertEqual([x["version"] for x in self.events if x["event"]=="finished"],[1,1,2,2,2])

    def test_failure(self):
        with self.assertRaises(ValueError):
            run_monitored(demo(True), {"revision_count":0},root=self.root)
        metrics = self.read()
        self.assertEqual(metrics["status"],"FAILED")
        self.assertEqual(metrics["totals"]["tokens"],148)
        self.assertEqual(metrics["totals"]["failures"],1)

    def test_separate_runs(self):
        for i in range(2):
            run_monitored(demo(), {"revision_count":0}, root=self.root)
        self.assertEqual(len(list(self.root.iterdir())),2)

    def test_missing_usage(self):
        def manual(state):
            record_usage(NS(usage=None))
            return {"status":"MANUAL_REVIEW_REQUIRED"}
        g = StateGraph(State)
        node_registrar(g)("manual_review", manual)
        g.add_edge(START,"manual_review")
        g.add_edge("manual_review",END)
        run_monitored(g.compile(),{"revision_count":0},root=self.root)
        metrics = self.read()
        self.assertEqual(metrics["status"],"MANUAL_REVIEW_REQUIRED")
        self.assertEqual(metrics["totals"]["missing_usage"],1)


if __name__ == "__main__":
    unittest.main()
