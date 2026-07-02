# AI Report Agent

> A multi-step LLM agent that turns a raw data file into a written **executive brief** — automatically.

![status](https://img.shields.io/badge/status-active-success) ![python](https://img.shields.io/badge/python-3.11-blue) ![license](https://img.shields.io/badge/license-MIT-green)

The agent uses **tool calling** to load data, compute real statistics deterministically (no hallucinated numbers), then writes a structured narrative brief grounded in those computed facts.

## Why it matters (business translation)
Analysts spend hours turning spreadsheets into readable summaries every week. This agent compresses that to seconds while keeping the math trustworthy — direct, measurable workflow-automation ROI (hours saved per report).

## Reference architecture
```mermaid
flowchart LR
  csv[Raw CSV] --> agent[LLM agent loop]
  agent -->|tool call| tools[Deterministic tools: stats, trends, top-N]
  tools --> agent
  agent --> brief[Executive brief: markdown]
```

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # add OPENAI_API_KEY

python -m src.run data/sample_sales.csv --title "Q2 Sales Review"
# writes output/Q2-Sales-Review.md
```

## What's inside
- `src/tools.py` — pandas-backed deterministic tools (summary stats, top-N, trend, group compare)
- `src/agent.py` — the tool-calling agent loop
- `src/run.py` — CLI entry point
- `data/sample_sales.csv` — demo data

## Results
- Generates a full executive brief in seconds, replacing manual spreadsheet-to-narrative reporting.
- Every figure in the brief is computed by deterministic tools, not the model — so the numbers are trustworthy, not hallucinated.

## License
MIT
