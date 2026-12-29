GAIA Self-Hosted Agent (vLLM)

- Purpose: Run the GAIA research workflow against your own vLLM OpenAI-compatible server.
- Key pieces: `vllm_client.py`, `research_bot/manager.py`, agent definitions in `research_bot/agents`, processors/tools in `agents_lib`, sample metadata in `classified_tests`, and example tool scripts in `tools_tests`.

Setup
- Install deps from repo root: `pip install -r requirements.txt`.
- Set env vars:
  - `VLLM_BASE_URL` (e.g., `http://<host>:8000/v1`)
  - `VLLM_API_KEY` (optional)
  - `VLLM_MODEL` (e.g., `meta-llama/Meta-Llama-3-8B-Instruct`)
- Optional for examples: `TAVILY_API_KEY`; Chrome path for BrowserUse in `tools_tests/test_browser_use_as_tool.py`.

Quick Run
- Single run: `python -m GAIA_self_hosted_agent.research_bot.main GAIA_self_hosted_agent/classified_tests/small_batch.jsonl my_submission.jsonl`
- Multi-run: `python GAIA_self_hosted_agent/run_gaia_manager.py GAIA_self_hosted_agent/classified_tests/small_batch.jsonl my_submission.jsonl 3 20`

Examples
- `python GAIA_self_hosted_agent/tools_tests/test_browser_use_as_tool.py`
- `python GAIA_self_hosted_agent/tools_tests/test_browser_use.py`
- `python GAIA_self_hosted_agent/tools_tests/test_gpt_researcher.py`
- `python GAIA_self_hosted_agent/tools_tests/test_gpt_researcher_as_tool.py`
- `python GAIA_self_hosted_agent/tools_tests/test_tavily_search_response.py`

