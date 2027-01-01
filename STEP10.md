# Step 10 · Local execution monitoring

Copy monitoring.py and test_monitoring.py beside main.py in the project you built through Step 9. Keep logs/ in .gitignore. The module uses the standard library. The tests use your existing LangGraph installation.

## 1. Check the monitor

Run `python -m unittest -v test_monitoring`. Expect four passing tests. FAILED and MANUAL_REVIEW_REQUIRED are deliberate sample outcomes. Test folders are temporary. The included sample_report.html uses simulated timings and token usage.

## 2. Register the graph nodes

In workflows/graph.py add this import at the top.

```python
from monitoring import node_registrar
```

Inside build_workflow(), directly after creating workflow, insert the register line.

```python
    workflow = StateGraph(WorkflowState)
    register = node_registrar(workflow)
```

In that file only, replace all 11 occurrences of `register(` with `register(`. Keep all arguments and edges unchanged.

## 3. Record token usage

Add `from monitoring import record_usage` to each of these five files.

- agents/research_agent.py
- agents/funding_agent.py
- agents/pitch_agent.py
- agents/peer_reviewer.py
- memory/embedding_service.py

In the four agent files, insert `record_usage(response)` immediately before each `record_usage(response)

content = response.choices[0].message.content`. Match the indentation of content. Do this in both run and refine for the pitch coach. There should be five chat recording lines in total.

In memory/embedding_service.py insert `record_usage(response, "embedding")` immediately before `embedding = response.data[0].embedding`. Leave existing print statements in place.

## 4. Monitor one execution

In main.py add `from monitoring import run_monitored`. Replace the entire workflow.invoke assignment with the following block.

```python
    final_state = run_monitored(
        workflow, initial_state, config={"recursion_limit": 50}
    )
```

Run `python main.py` once. Open the printed report path. A normal first-pass approval has 5 chat responses, plus embedding responses if memory is active. Each revision adds 3 chat responses. Check both reviewer rows and the refinement row. An initial approval skips refinement.

## 5. Inspect the evidence

Each logs/<run_id>/ folder holds trace.jsonl (events), metrics.json (summary) and report.html (interactive timeline). A step means one graph node execution. The per-agent average includes the same agent's generation, review or revision nodes. Version numbers identify the current draft. Memory retrieval reports match counts. Handoff names come from your Step 7 records. Read the next step after each decision to see which branch ran.

Only monitored invocations record metrics. Token totals include SDK-reported usage from instrumented responses, including responses that later failed parsing. They cannot capture unreported usage, SDK network retries or exact billing. The monitor excludes source documents, raw error messages, prompt text and keys. It retains operational metadata including agent labels. Keep your separate Step 9 output files private. The wrapper targets the sequential synchronous graph from Step 9.

The monitor does not change your Step 9 review or routing logic. The earlier test_handoff.py requires a peer review mock to remain offline. Run only the specified monitoring tests for this step.
