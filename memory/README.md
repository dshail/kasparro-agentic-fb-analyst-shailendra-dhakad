# Memory Directory

## Purpose
Stores short-term memory for iterative learning across analysis runs.

## Files

### insights_history.jsonl
Line-delimited JSON storing validated hypotheses from previous runs.

Format:
```json
{"run_id": "20250124_220000", "hypothesis": "...", "confidence": 0.82, "timestamp": "..."}
```

### Features
- Confidence decay for stale insights
- Pattern recognition (e.g., recurring creative fatigue signals)
- Learning from previous analyses

## Usage

The system automatically:
1. Loads historical insights when starting analysis
2. Incorporates patterns into current hypothesis generation
3. Appends validated insights after each run
4. Decays confidence of insights older than 30 days
