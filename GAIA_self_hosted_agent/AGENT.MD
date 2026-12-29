# GAIA Self-Hosted Agent (vLLM)

## Overview
This folder contains a self-hosted variant of the GAIA agent stack configured to talk to a vLLM OpenAI-compatible endpoint. It mirrors the GAIA design workflow (plan → search → write → evaluate → judge), but swaps external OpenAI calls for your own vLLM server via `vllm_client.py`.

## Folder Structure
- `vllm_client.py`: Initializes the OpenAI-compatible client pointing at your vLLM endpoint and exports `VLLM_MODEL` and `VLLM_BASE_URL`.
- `run_gaia_manager.py`: Multi-run orchestrator that executes multiple concurrent GAIA runs and writes separate submission files.
- `research_bot/`
  - `manager.py`: Orchestrates the full workflow (planning, searching, writing, evaluating, judging).
  - `agents/`: Agent definitions for planner/search/writer/evaluator/judge built on the Agents SDK.
  - `README.md`: Notes specific to the research bot.
- `agents_lib/`: Media processors and utility tools (OCR, STT, file routing, code interpreter, web search, etc.).
- `classified_tests/`: GAIA JSONL metadata for sample runs.
- `gaia_media/`: Media files referenced by the metadata.
- `tools_tests/`: Example scripts that exercise tools/integration scenarios (BrowserUse, Tavily, GPT Researcher).

## Configuration
Set the following environment variables so agents route traffic to your vLLM server:
- `VLLM_BASE_URL`: OpenAI-compatible base URL (e.g., `http://<host>:8000/v1`).
- `VLLM_API_KEY`: Optional API key if the server enforces auth (default: `x`).
- `VLLM_MODEL`: Default model identifier (defaults to a Qwen thinking model; override as needed).

Optional variables used by some example tools/tests:
- `TAVILY_API_KEY` for Tavily search examples.
- Google Chrome path for BrowserUse in `tools_tests/test_browser_use_as_tool.py` (`BrowserSession(executable_path=...)`).

## Quickstart
1) Install dependencies from the repo root:
   - `pip install -r requirements.txt`

2) Export vLLM settings (example):
   - `export VLLM_BASE_URL="http://<pod_ip_or_host>:8000/v1"`
   - `export VLLM_API_KEY="x"`
   - `export VLLM_MODEL="meta-llama/Meta-Llama-3-8B-Instruct"` (or your model)

3) Sanity-check a single research run:
   - `python -m GAIA_self_hosted_agent.research_bot.main GAIA_self_hosted_agent/classified_tests/small_batch.jsonl my_submission.jsonl`

## Multi-Run Orchestration
Use the manager script to run the same batch multiple times concurrently and write separate outputs:
- `python GAIA_self_hosted_agent/run_gaia_manager.py GAIA_self_hosted_agent/classified_tests/small_batch.jsonl my_submission.jsonl 3 20`
  - Arguments: `<metadata.jsonl> <submission_base.jsonl> <num_runs> [max_concurrency]`
  - Writes: `my_submission_1.jsonl`, `my_submission_2.jsonl`, `my_submission_3.jsonl`.

## Tooling Demos (Optional)
Example scripts that exercise tools and integrations live against the vLLM endpoint:
- `python GAIA_self_hosted_agent/tools_tests/test_browser_use_as_tool.py` (uses BrowserUse as a tool via Agents SDK; requires Chrome)
- `python GAIA_self_hosted_agent/tools_tests/test_browser_use.py` (direct BrowserUse run with OpenAI-compatible Chat API)
- `python GAIA_self_hosted_agent/tools_tests/test_gpt_researcher.py`
- `python GAIA_self_hosted_agent/tools_tests/test_gpt_researcher_as_tool.py`
- `python GAIA_self_hosted_agent/tools_tests/test_tavily_search_response.py`

## Telemetry & Tracing
The code includes optional Logfire instrumentation. To disable, comment out or remove `logfire.configure()`/`instrument_*` calls in the scripts you run. By default, `vllm_client.py` configures the Agents SDK with `use_for_tracing=False` so traces are not captured automatically.

