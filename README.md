# Kasparro — Agentic Facebook Performance Analyst

## Quick Start
```bash
python -V  # should be >= 3.10
python -m venv .venv && source .venv/bin/activate  # win: .venv\Scripts\activate
pip install -r requirements.txt
python src/run.py "Analyze ROAS drop in last 7 days"
```

## Data
- Place `synthetic_fb_ads_undergarments.csv` in `data/` folder
- Or use sample data: `data/sample_fb_ads.csv`
- See `data/README.md` for details

## Config
Edit `config/config.yaml`:
```yaml
python: "3.10"
random_seed: 42
confidence_min: 0.6
use_sample_data: false
data_csv: "data/synthetic_fb_ads_undergarments.csv"
```

## Repo Map
- `src/agents/` — planner.py, data_agent.py, insight_agent.py, evaluator.py, creative_generator.py
- `src/utils/` — logger.py, stats_utils.py
- `prompts/` — *.md prompt files with variable placeholders
- `reports/` — report.md, insights.json, creatives.json
- `logs/` — json traces
- `tests/` — test_evaluator.py, test_pipeline.py
- `memory/` — insights_history.jsonl (short-term memory)

## Run
```bash
python src/run.py "Analyze ROAS drop in last 7 days"
# or
python src/run.py "Why did CTR decrease for Campaign X?"
```

## Outputs
- `reports/report.md` — Marketer-friendly summary
- `reports/insights.json` — Validated hypotheses with confidence scores
- `reports/creatives.json` — Creative recommendations
- `logs/run_<timestamp>.json` — Agent reasoning traces

## Testing
```bash
pytest tests/
```

## Architecture
See `agent_graph.md` for system design and data flow diagram.

## Release
- Tag: `v1.0`

## Self-Review
Complete internal checklist in `EVAL_CHECKLIST.md`
