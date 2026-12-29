# GAIA Agent System

This project implements a multi‑agent system that runs GAIA benchmark questions end‑to‑end: it ingests GAIA metadata and media, performs targeted research, composes an answer with a reasoning trace, and writes a GAIA‑style JSONL submission.

It is built on the OpenAI Agents Python library (imported as `agents`) and uses OpenAI APIs for reasoning, vision, code execution, and audio transcription.

## What It Does

- **Process GAIA tasks:** Read each JSONL line (`task_id`, `Question`, …), locate the corresponding media by `task_id`, and extract usable text/context.
- **Plan → Search → Write → Judge:** A planner proposes research items; a search agent executes them (context and/or web); a writer produces structured reasoning and an answer; a judge checks agreement across multiple writers and can request more research.
- **Produce submissions:** Save `{task_id, model_answer, reasoning_trace}` per task in a JSONL file ready for GAIA scoring.

## Core Workflow

1. **Route media**: `FileRouterAgent` maps a `task_id` to a file in `gaia_media/` and infers MIME type.
2. **Extract context**: The appropriate processor converts media to text (vision for images/PDFs, STT for audio, parsing for docx/xlsx/pptx/zip/pdb/txt/json/py).
3. **Plan research**: `planner_agent` proposes a list of queries with a `source` of `context` or `web`.
4. **Execute research (parallel)**: `search_agent` runs queries using tools (web search, file search if configured, code interpreter), always with the extracted context available.
5. **Evaluate and extend**: `evaluator_agent` may request one additional round of searches if evidence is insufficient.
6. **Write answers (multi‑writer)**: Two writers independently produce `{reasoning, answer}`.
7. **Judge + feedback loop**: `judge_agent` checks for consensus or picks a best answer (forced after max rounds). Feedback can trigger more research and a rewrite.
8. **Persist output**: Write a JSON line with `task_id`, `model_answer`, and `reasoning_trace`.

## Key Components

- `GAIA_agent_design/research_bot/manager.py:1`: Orchestrates the full pipeline with concurrency, error isolation, and JSONL I/O.
- `GAIA_agent_design/agents_lib/file_router.py:1`: Indexes `gaia_media/` and returns an `Attachment` for each `task_id`.
- `GAIA_agent_design/agents_lib/processors/processor_utils.py:1`: Chooses the correct processor by MIME; see individual processors for formats supported.
- `GAIA_agent_design/research_bot/agents/planner_agent.py:1`: Produces a `SearchPlan` of `SearchItem`s (`source`, `reason`, `query`). Model: `o4-mini`.
- `GAIA_agent_design/research_bot/agents/search_agent.py:1`: Executes searches using tools. Model: `gpt-4.1` with Web Search, optional File Search, and Code Interpreter.
- `GAIA_agent_design/research_bot/agents/evaluator_agent.py:1`: Requests more research if needed. Model: `o4-mini`.
- `GAIA_agent_design/research_bot/agents/writer_agent.py:1`: Emits structured `{reasoning, answer}`. Model: `o3`.
- `GAIA_agent_design/research_bot/agents/judge_agent.py:1`: Checks agreement across writers and can force a best answer. Model: `o4-mini`.

## Media Processing

- **Text/JSON/Python:** `TextProcessorAgent` decodes and pretty‑prints JSON when possible.
- **DOCX:** `DocxProcessorAgent` extracts paragraphs and tables.
- **XLSX/CSV:** `ExcelProcessorAgent` converts to CSV text and includes simple color capture.
- **PPTX:** `PPTXProcessorAgent` extracts slide text, tables, and notes.
- **PDF:** `PDFVisionAgent` uploads the file and uses `gpt-4.1` to read content.
- **Images:** `ImageVisionAgent` encodes the image and uses `gpt-4.1` vision.
- **Audio:** `AudioSTTAgent` transcribes via `gpt-4o-transcribe`.
- **ZIP:** `ZipProcessorAgent` inspects entries and recursively processes supported formats.
- **PDB:** `PDBProcessorAgent` summarizes chains/residues.

All processors return a text summary that becomes “Context” for planning and search.

## Tools

- **Web search:** `agents.WebSearchTool` (see `agents_lib/tools/web_search_tool.py:1`).
- **File search (optional):** `agents.FileSearchTool` if you provide `vector_store_ids` (see `agents_lib/tools/file_search_tool.py:1`).
- **Code execution:** `agents.CodeInterpreterTool` (see `agents_lib/tools/code_interpreter.py:1`). When unavailable, use local sandbox `run_python` in `agents_lib/tools/sandbox.py`.
- **Audio transcription (helper):** `transcribe_audio` function tool (see `agents_lib/tools/audio_transcription_tool.py:1`).
- **Azure evaluator (optional):** `azure_task_adherence` function tool returns a score/feedback (see `agents_lib/tools/azure_evaluation_tool.py:1`).

## Running

- Single submission run:
  - `python -m GAIA_agent_design.research_bot.main GAIA_agent_design/classified_tests/metadata.sorted.jsonl my_submission.jsonl`
- Repeatable runs with concurrency control (writes `…_1.jsonl`, `…_2.jsonl`, …):
  - `python GAIA_agent_design/run_gaia_manager.py GAIA_agent_design/classified_tests/metadata.sorted.jsonl out/submission.jsonl 5 20`

Requirements:

- `OPENAI_API_KEY` must be set for model calls. The system uses `logfire` tracing and instruments the Agents SDK.
- Install dependencies with uv from the pinned `requirements.txt` in the repo root:
  - `uv venv .venv && source .venv/bin/activate`
  - `uv pip install -r requirements.txt`
  - If you edit `requirements.in`, recompile: `uv pip compile requirements.in --universal --output-file requirements.txt`

## Output Schema

Each output line is a JSON object:

```json
{"task_id": "…", "model_answer": "…", "reasoning_trace": "…"}
```

- `task_id`: Copied from GAIA metadata.
- `model_answer`: The judge‑selected or writer answer (normalized by the judge when forced).
- `reasoning_trace`: Concatenated reasoning from all writers in the final round.

## Folder Guide

- `GAIA_agent_design/research_bot/`: Agents and orchestrator used for GAIA.
- `GAIA_agent_design/agents_lib/`: Reusable file processors and tool helpers.
- `GAIA_agent_design/gaia_media/`: GAIA media files named by `task_id`.
- `GAIA_agent_design/classified_tests/*.jsonl`: GAIA metadata inputs and small samples.
- `GAIA_agent_design/run_gaia_manager.py`: Batched runner with concurrency.

## Configuration Notes

- **Models:** Change model choices in the agent definitions:
  - Planner: `research_bot/agents/planner_agent.py`
  - Search: `research_bot/agents/search_agent.py`
  - Evaluator: `research_bot/agents/evaluator_agent.py`
  - Writer: `research_bot/agents/writer_agent.py`
  - Judge: `research_bot/agents/judge_agent.py`
- **Concurrency:** Set via the `max_concurrency` argument when creating `GAIAResearchManager` (see `run_gaia_manager.py`).
- **Vector store (optional):** Provide `vector_store_ids` in `agents_lib/tools/file_search_tool.py` to enable File Search.

## Limitations & Tips

- Audio and large PDFs rely on external APIs; ensure quotas are sufficient.
- The Azure evaluator and File Search are optional. If unused, they are safely skipped.
- For strict GAIA formatting, the writer prompt enforces minimal answers (numbers, concise strings, or comma‑separated lists) and unit/rounding checks.
