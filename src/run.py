#!/usr/bin/env python3
import yaml
import json
import numpy as np
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.planner import PlannerAgent
from agents.data_agent import DataAgent
from agents.insight_agent import InsightAgent
from agents.evaluator import EvaluatorAgent
from agents.creative_generator import CreativeGeneratorAgent
from utils.logger import AgentLogger

def load_config(config_path: str = "config/config.yaml") -> dict:
    """Load configuration"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def convert_numpy(obj):
    """Recursively convert NumPy/Pandas types to native Python types."""
    if isinstance(obj, dict):
        return {k: convert_numpy(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy(v) for v in obj]
    elif isinstance(obj, np.generic):
        return obj.item()
    elif hasattr(obj, 'tolist'):
        return obj.tolist()
    else:
        return obj

def save_json(data, filepath):
    data = convert_numpy(data)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

def generate_markdown_report(insights: list, creatives: list, data_summary: dict) -> str:
    """Generate marketer-friendly report"""
    report = f"""# Facebook Ads Performance Analysis Report

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Executive Summary

Total Spend: ${data_summary['summary']['total_spend']:,.2f}
Average ROAS: {data_summary['summary']['avg_roas']:.2f}
Average CTR: {data_summary['summary']['avg_ctr']:.4f}
Date Range: {data_summary['summary']['date_range'][0]} to {data_summary['summary']['date_range'][1]}
Total Campaigns: {data_summary['summary']['total_campaigns']}

---

## Key Insights

"""

    for i, insight in enumerate(insights, 1):
        status = "✓ Validated" if insight.get('validated') else "○ Not Validated"
        confidence = insight.get('confidence_score', 0) * 100

        report += f"""
### {i}. {insight['hypothesis']} [{status}]

**Confidence**: {confidence:.0f}%
**Category**: {insight.get('category', 'N/A')}

**Evidence**: {insight.get('evidence', 'N/A')}

**Recommendation**: {insight.get('recommendation', 'N/A')}

---
"""

    if creatives:
        report += "\n## Creative Recommendations\n\n"

        for i, creative in enumerate(creatives[:5], 1):
            report += f"""
### {i}. {creative['campaign']}

**Current CTR**: {creative['current_ctr']:.4f}
**Benchmark CTR**: {creative['benchmark_ctr']:.4f}
**Gap**: {(creative['benchmark_ctr'] - creative['current_ctr']) / creative['current_ctr'] * 100:.1f}%

**Recommended Creatives**:
"""
            for j, rec in enumerate(creative['recommended_creatives'], 1):
                report += f"""
{j}. *{rec['message'][:100]}...*
   - Type: {rec['creative_type']}
   - Rationale: {rec['rationale']}
"""
            report += "\n---\n"

    report += "\n## Data Summary\n\n"
    report += f"""
**Platform Performance**:
"""
    for platform in data_summary.get('platform_stats', []):
        report += f"\n- {platform['platform']}: Avg ROAS {platform['avg_roas']:.2f}, Spend Share {platform['spend_share']*100:.1f}%"

    return report

def main(user_query: str):
    """Main orchestrator"""
    print(f"\n{'='*60}")
    print(f"Kasparro Agentic Facebook Performance Analyst")
    print(f"{'='*60}\n")
    print(f"Query: {user_query}\n")

    # Load config
    config = load_config()

    # Initialize logger
    logger = AgentLogger(config['log_dir'])
    logger.log_agent("orchestrator", {"user_query": user_query}, {"status": "started"})

    # Initialize agents
    planner = PlannerAgent(config)
    data_agent = DataAgent(config)
    insight_agent = InsightAgent(config)
    evaluator = EvaluatorAgent(config)
    creative_gen = CreativeGeneratorAgent(config)

    # Step 1: Plan
    print("→ Planner Agent: Generating task plan...")
    task_plan = planner.parse_query(user_query)
    logger.log_agent("planner", user_query, task_plan)
    print(f"  Generated {len(task_plan)} tasks\n")

    # Step 2: Data Agent
    print("→ Data Agent: Loading and summarizing dataset...")
    data_summary = data_agent.load_and_summarize(config['data_csv'], user_query)
    logger.log_agent("data_agent", config['data_csv'], {
        "summary": data_summary['summary'],
        "campaigns_count": len(data_summary['campaigns'])
    })
    print(f"  Processed {data_summary['summary']['total_records']} records")
    print(f"  Found {data_summary['summary']['total_campaigns']} campaigns\n")

    # Step 3: Insight Agent
    print("→ Insight Agent: Generating hypotheses...")
    hypotheses = insight_agent.generate_hypotheses(data_summary, config['data_csv'])
    logger.log_agent("insight_agent", "data_summary", hypotheses)
    print(f"  Generated {len(hypotheses)} hypotheses\n")

    # Step 4: Evaluator Agent
    print("→ Evaluator Agent: Validating hypotheses...")
    validated_insights = evaluator.validate_hypotheses(hypotheses, data_summary, config['data_csv'])
    logger.log_agent("evaluator", hypotheses, validated_insights)

    validated_count = sum(1 for i in validated_insights if i.get('validated'))
    print(f"  Validated {validated_count}/{len(validated_insights)} hypotheses\n")

    # Step 5: Creative Generator
    print("→ Creative Generator: Generating recommendations...")
    creative_recommendations = creative_gen.generate_recommendations(
        data_summary, validated_insights, config['data_csv']
    )
    logger.log_agent("creative_generator", "data_summary", creative_recommendations)
    print(f"  Generated recommendations for {len(creative_recommendations)} campaigns\n")

    # Save outputs
    print("→ Saving outputs...")
    output_dir = Path(config['output_dir'])
    output_dir.mkdir(parents=True, exist_ok=True)

    save_json(validated_insights, output_dir / "insights.json")
    save_json(creative_recommendations, output_dir / "creatives.json")

    # Generate markdown report
    report_md = generate_markdown_report(validated_insights, creative_recommendations, data_summary)
    with open(output_dir / "report.md", 'w', encoding='utf-8') as f:
        f.write(report_md)

    logger.save()

    print(f"\n{'='*60}")
    print("✓ Analysis Complete!")
    print(f"{'='*60}")
    print(f"\nOutputs saved to '{output_dir}/':")
    print(f"  - insights.json ({len(validated_insights)} insights)")
    print(f"  - creatives.json ({len(creative_recommendations)} recommendations)")
    print(f"  - report.md (marketer summary)")
    print(f"\nLogs: {logger.log_file}\n")

    # Print summary
    print("\nKey Findings:")
    for insight in validated_insights[:3]:
        status = "✓" if insight.get('validated') else "○"
        print(f"  {status} {insight['hypothesis']} (confidence: {insight.get('confidence_score', 0)*100:.0f}%)")

if __name__ == '__main__':
    user_query = sys.argv[1] if len(sys.argv) > 1 else "Analyze ROAS drop in last 7 days"
    main(user_query)
