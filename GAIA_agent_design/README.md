# GAIA Agent System

Multi‑agent system to run GAIA benchmark questions end‑to‑end using the OpenAI Agents Python library. It ingests GAIA metadata and media, plans and executes research, writes concise answers with reasoning traces, and emits GAIA‑style JSONL submissions.

For a deep dive into agents, tools, and flow, see `GAIA_agent_design/AGENT.MD`.

## Features

- Plan → Search → Evaluate → Write → Judge pipeline with parallelism
- Vision (images, PDFs), audio transcription, and rich document parsing
- Optional tools: File Search, Azure Task Adherence evaluator, local sandbox
- Batched runner with configurable concurrency

## Prerequisites

- Python 3.10+
- `OPENAI_API_KEY` set in your environment
- uv (recommended): https://docs.astral.sh/uv/

Install dependencies with uv (pinned from `requirements.txt`):

```bash
# optional: create a local venv
uv venv .venv && source .venv/bin/activate

# install exact pinned deps
uv pip install -r requirements.txt

# if you edit dependencies in requirements.in, re‑compile:
uv pip compile requirements.in --universal --output-file requirements.txt
```

Alternative using pip only:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Quickstart

1) Place GAIA JSONL metadata files under `GAIA_agent_design/classified_tests/` and associated media under `GAIA_agent_design/gaia_media/` (media files are named by `task_id`).

2) Run a single submission:

```bash
python -m GAIA_agent_design.research_bot.main GAIA_agent_design/classified_tests/metadata.sorted.jsonl my_submission.jsonl
```

3) Run multiple submissions with concurrency (writes `…_1.jsonl`, `…_2.jsonl`, …):

```bash
python GAIA_agent_design/run_gaia_manager.py GAIA_agent_design/classified_tests/metadata.sorted.jsonl out/submission.jsonl 5 20
```

Outputs are written as JSONL where each line is:

```json
{"task_id":"…","model_answer":"…","reasoning_trace":"…"}
```

## Project Layout

- `GAIA_agent_design/research_bot/` – Orchestrator and agents used for GAIA
- `GAIA_agent_design/agents_lib/` – File processors and tool helpers
- `GAIA_agent_design/gaia_media/` – Media files referenced by `task_id`
- `GAIA_agent_design/classified_tests/*.jsonl` – GAIA metadata inputs
- `GAIA_agent_design/run_gaia_manager.py` – Batched runner with concurrency
- `GAIA_agent_design/AGENT.MD` – Architecture and design details

## Configuration

- Models are set inside agent files:
  - Planner – `GAIA_agent_design/research_bot/agents/planner_agent.py`
  - Search – `GAIA_agent_design/research_bot/agents/search_agent.py`
  - Evaluator – `GAIA_agent_design/research_bot/agents/evaluator_agent.py`
  - Writer – `GAIA_agent_design/research_bot/agents/writer_agent.py`
  - Judge – `GAIA_agent_design/research_bot/agents/judge_agent.py`
- Concurrency via `max_concurrency` (see `GAIA_agent_design/run_gaia_manager.py`).
- Optional File Search: provide `vector_store_ids` in `GAIA_agent_design/agents_lib/tools/file_search_tool.py`.

## Troubleshooting

- Missing `agents` package: ensure install via `uv pip install -r requirements.txt` or `pip install -r requirements.txt` (this includes `openai-agents[voice]==0.0.19`).
- Vision/STT failures: ensure `OPENAI_API_KEY` is set and you have quota.
- Large PDFs/images: API limits may apply; try smaller batches or fewer concurrent tasks.

## See Also

- Detailed architecture: `GAIA_agent_design/AGENT.MD`
