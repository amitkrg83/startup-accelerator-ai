# Startup Accelerator AI

Startup Accelerator AI is a multi-agent application that turns a startup domain into market research, funding options, a 12-slide investor pitch, peer-review feedback, and revision history.

The project includes:

- A real Azure OpenAI workflow
- A fully offline Streamlit demo
- Optional founder-specific memory with ChromaDB
- LangGraph orchestration
- Pydantic output validation
- Execution tracing, token metrics, and HTML reports
- CLI and Streamlit interfaces

## Features

### Specialist agents

- **Research Agent** identifies target customers, market trends, competitors, opportunities, risks, and a recommended startup idea.
- **Funding Advisor** recommends a funding stage and candidate funding programs.
- **Pitch Coach** creates a 12-slide pitch and revises it using peer-review feedback.
- **Peer reviewers** evaluate the pitch for research accuracy and funding consistency.

### Workflow

```text
Startup domain
      |
      v
Retrieve optional memory
      |
      v
Research Agent
      |
      v
Funding Advisor
      |
      v
Pitch Coach
      |
      v
Research peer review
      |
      v
Funding peer review
      |
      v
Evaluation
      |
      +--> Approved --> Save memory and results
      |
      +--> Revision needed --> Refine pitch --> Review again
      |
      +--> Revision limit reached --> Manual review
```

A pitch is approved only when both reviewers approve, each score is at least 80, and neither reviewer reports issues.

### Offline demo

The Streamlit offline demo uses a fixed fictional fintech case and does not call Azure OpenAI or ChromaDB. It is useful for rehearsing the interface and workflow without incurring Azure charges.

## Interface

Start the Streamlit application with:

```bash
.venv/bin/python -m streamlit run app.py --server.address localhost
```

Then open:

```text
http://localhost:8501
```

The application includes:

- Offline demo and Azure workflow modes
- Research, funding, and pitch views
- 12 individually selectable pitch slides
- Peer-review scores and feedback
- Revision history
- Markdown, HTML, and ZIP downloads
- Execution timings and token usage

## Requirements

- Python 3.12
- Azure OpenAI access for the live workflow
- Azure OpenAI embedding deployment for optional memory
- Dependencies in `requirements.txt`

Create and activate a virtual environment if it has not already been created:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Azure configuration

Copy `.env.example` to `.env`, then provide values for your Azure OpenAI resources:

```dotenv
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_VERSION=
AZURE_OPENAI_CHAT_DEPLOYMENT=
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=
AZURE_OPENAI_EMBEDDING_MODEL=
```

Do not commit `.env`, logs, generated outputs, or `chroma_db/`. The repository `.gitignore` already excludes these paths.

The live workflow calls Azure OpenAI and may incur charges. Optional memory requires the embedding deployment to be configured.

## Run the CLI

With an activated virtual environment:

```bash
python main.py
```

Enter a startup domain when prompted. The final state and generated files will be printed in the terminal.

## Memory

Optional memory uses Azure embeddings and a local ChromaDB vector store:

- Previous knowledge is retrieved before research begins.
- Approved agent output can be stored after the workflow completes.
- Retrieved memories are scoped by the local founder ID.
- Memory is not authentication or authorization.

Memory is disabled by default in the Streamlit interface.

## Project structure

```text
agents/          Specialist and peer-review agents
config/          Azure OpenAI client and environment settings
memory/          Embedding and ChromaDB memory services
models/          Pydantic data models
prompts/         Agent and reviewer prompts
workflows/       LangGraph workflow, state, nodes, validation, and handoffs
outputs/         Generated JSON results and quality reports
logs/            Per-run metrics, traces, and HTML reports
chroma_db/       Local vector database
app.py           Streamlit interface
main.py          Command-line interface
demo_graph.py    Offline simulated workflow
monitoring.py    Workflow tracing and metrics
```

## Workflow state

The LangGraph state contains:

- Startup domain and founder ID
- Research, funding, and pitch results
- Retrieved memories
- Peer-review results and history
- Pitch versions
- Feedback
- Revision count and revision limit
- Average score
- Review and workflow status
- Agent handoff history

Domain consistency, JSON structure, 12-slide numbering, pitch identity, and investor-question counts are validated before results are accepted.

## Generated outputs

Azure workflow runs write these files to `outputs/`:

- `research_result.json`
- `funding_result.json`
- `pitch_result.json`
- `handoff_history.json`
- `review_history.json`
- `pitch_versions.json`
- `quality_report.json`

Live and demo Streamlit runs also create a separate monitored run directory under `logs/ui/` containing:

- `trace.jsonl`
- `metrics.json`
- `report.html`

The run report is available as an HTML download and may be included in the full ZIP download.

## Testing

Run the full test suite:

```bash
PYTHONPATH=. .venv/bin/python -m pytest -q
```

The monitoring tests can also be run directly:

```bash
.venv/bin/python -m unittest -v test_monitoring
```

The Streamlit UI tests use Streamlit's in-process testing API:

```bash
.venv/bin/python -m unittest -v test_ui
```

The test suite covers configuration, Azure connectivity setup, agents, handoffs, memory, the feedback loop, workflow behavior, monitoring, and UI states.

## Safety and review notes

This project is intended for research assistance and demonstration. Funding programs, eligibility, dates, terms, and market claims must be verified with official providers. It should not be treated as financial, legal, investment, or regulatory advice.

The offline demo is fully synthetic. The live workflow returns AI-generated content and may include unsupported assumptions. Review every claim before presenting or sharing a generated pitch.