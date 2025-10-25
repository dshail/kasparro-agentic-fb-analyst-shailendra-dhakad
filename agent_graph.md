# Agentic System Graph — Kasparro Facebook Performance Analyst

## System Architecture

### Agents & Responsibilities

1. **Planner Agent**
   - **Role**: Query parser and task orchestrator
   - **Input**: User query (e.g., "Analyze ROAS drop")
   - **Output**: JSON task plan with subtasks and dependencies
   - **Reasoning**: Think → Analyze → Conclude → Reflect

2. **Data Agent**
   - **Role**: Data loader, cleaner, and summarizer
   - **Input**: Dataset path, user query context
   - **Output**: JSON data summary (aggregates, time series, campaign stats)
   - **Key Metrics**: Spend totals, ROAS trends, CTR by platform, audience performance

3. **Insight Agent**
   - **Role**: Hypothesis generator for performance changes
   - **Input**: Data summary from Data Agent
   - **Output**: JSON array of hypotheses with rationale and prior confidence
   - **Examples**: "Audience fatigue in retargeting", "Creative underperformance", "Budget reallocation impact"

4. **Evaluator Agent**
   - **Role**: Quantitative hypothesis validator
   - **Input**: Hypotheses from Insight Agent, raw data
   - **Methods**: Change-point detection, regression analysis, statistical tests
   - **Output**: Validated hypotheses with evidence scores and confidence levels

5. **Creative Generator Agent**
   - **Role**: Creative recommendation engine
   - **Input**: Low-CTR campaigns, top-performing creative messages
   - **Output**: New creative variants (headlines, CTAs, messages)
   - **Approach**: Dataset-grounded learning from high-performers

## Data Flow

```
User Query
    ↓
[Planner Agent] ← Reflection loop if confidence < threshold
    ↓
    ├→ [Data Agent] → Data Summary
    │       ↓
    ├→ [Insight Agent] → Hypotheses
    │       ↓
    ├→ [Evaluator Agent] → Validated Insights
    │       ↓
    └→ [Creative Generator] → Creative Recommendations
            ↓
    [Orchestrator] → Generates outputs:
        - reports/insights.json
        - reports/creatives.json
        - reports/report.md
        - logs/run_<timestamp>.json
```

## Memory System

- **Short-term Memory**: `memory/insights_history.jsonl`
- **Purpose**: Store validated hypotheses across runs
- **Features**: 
  - Confidence decay for stale insights
  - Pattern recognition (e.g., recurring creative fatigue)
  - Learning from previous analyses

## Reflection & Retry Logic

Each agent includes self-critique capabilities:
- If confidence < 0.6 → Request additional data/context
- If evidence is weak → Retry with refined hypothesis
- If creative diversity < 2 → Re-sample from dataset

## Output Schema

### insights.json
```json
[
  {
    "id": "H1",
    "hypothesis": "Retargeting audience fatigue caused CTR drop",
    "evidence": "30% CTR decline over 14 days for Retargeting segment",
    "confidence": 0.82,
    "validation_method": "change_point_detection"
  }
]
```

### creatives.json
```json
[
  {
    "campaign": "Men ComfortMax Launch",
    "current_creative": "Old message...",
    "recommended_creatives": [
      "Breathable organic cotton that moves with you",
      "Wirefree ease, cloudsoft cups"
    ],
    "insight_reference": "H3"
  }
]
```
