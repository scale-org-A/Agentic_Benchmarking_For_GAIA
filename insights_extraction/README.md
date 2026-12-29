Insights Extraction Pipeline

Overview
- Extract and analyze GAIA agent traces from Logfire.
- Pipeline: query recent traces → fetch full spans per trace → compute per‑trace insights → generate figures.

Prerequisites
- Python 3.10+
- Install deps from repo root: `pip install -r requirements.txt`
- Env: `LOGFIRE_READ_TOKEN` (read token for Logfire)
- GAIA metadata JSONL with `task_id` and `Level` (e.g., `GAIA_agent_design/classified_tests/metadata.sorted.jsonl`).

Folder Layout
- `scripts/`: Entry scripts for each pipeline phase
  - `logfire_client_example.py`: Query N latest root traces (parent spans only)
  - `fetch_traces_from_id.py`: Fetch all spans for each `trace_id` in the CSV
  - `logfire_single_trace_extract.py`: Fetch one trace by hard-coded `trace_id`
  - `parse_insights.py`: Build per‑trace metrics (tokens, durations, roles, level)
  - `plot_insights.py`: Create figures from the per‑trace metrics
- `data/raw/`: Raw query outputs (CSV/Parquet)
- `data/processed/`: Full span tables per trace (e.g., `*_full.parquet`)
- `data/insights/`: Aggregated per‑trace metrics
- `data/inputs/`: Extra inputs (e.g., question levels JSONL)
- `figs/validation/`: Generated figures
- `results/`: Misc result snapshots (optional)

Pipeline Steps
1) Query recent root traces (top‑level spans)
   - Edit `N` inside `scripts/logfire_client_example.py` if desired.
   - Run: `python insights_extraction/scripts/logfire_client_example.py`
   - Outputs:
     - `data/raw/validation_traces.csv`
     - `data/raw/validation_traces.parquet`

2) Fetch full spans for those traces
   - Run: `python insights_extraction/scripts/fetch_traces_from_id.py`
   - Reads: `data/raw/validation_traces.csv` (uses first 165 unique `trace_id`s)
   - Writes: `data/processed/validation_traces_full.parquet`

   Optional single‑trace sample:
   - Edit `trace_id` in `scripts/logfire_single_trace_extract.py`
   - Run: `python insights_extraction/scripts/logfire_single_trace_extract.py`
   - Writes: `data/raw/logfire_sample_traces.{parquet,csv}`

3) Compute per‑trace insights
   - Run:
     - `python insights_extraction/scripts/parse_insights.py \
         --parquet insights_extraction/data/processed/validation_traces_full.parquet \
         --metadata GAIA_agent_design/classified_tests/metadata.sorted.jsonl \
         --out insights_extraction/data/insights/validation_traces_insights`
   - Writes:
     - `data/insights/validation_traces_insights.parquet`
     - `data/insights/validation_traces_insights.csv`

4) Plot figures from insights
   - Defaults: reads `TRACE_SUMMARY_PARQUET` env or `data/insights/validation_traces_insights.parquet`
   - Run: `python insights_extraction/scripts/plot_insights.py`
   - Outputs to `figs/validation/` (override via `OUTDIR` env)

Included Sample Artifacts
- `data/raw/logfire_latest_30_traces.csv` and `data/processed/logfire_latest_30_traces_full.parquet` demonstrate the workflow on a small set.
- `data/insights/trace_insights.*` and `data/insights/validation_traces_insights.*` are example outputs of the aggregation step.
- `results/selected_res_1.jsonl`, `results/all_res_1.jsonl` are example result snapshots unrelated to the core pipeline.

Conventions
- “raw”: direct Logfire query outputs (lists of root spans or single traces)
- “processed”: full span tables (every span for each `trace_id`), usually `*_full.parquet`
- “insights”: per‑trace aggregates with roles, tokens, durations, levels

Troubleshooting
- Ensure `LOGFIRE_READ_TOKEN` is set.
- If `parse_insights.py` raises missing fields, verify the metadata JSONL path and that it contains `task_id` and `Level`.
- Use `TRACE_SUMMARY_PARQUET` and `OUTDIR` env vars with `plot_insights.py` to customize inputs/outputs.
