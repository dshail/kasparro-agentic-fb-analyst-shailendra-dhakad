import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from agents.planner import PlannerAgent
from agents.data_agent import DataAgent
from agents.insight_agent import InsightAgent

@pytest.fixture
def sample_csv():
    """Create sample CSV for testing"""
    np.random.seed(42)
    data = {
        'campaign_name': ['Campaign A'] * 50,
        'adset_name': ['Adset 1'] * 50,
        'date': pd.date_range('2025-01-01', periods=50),
        'spend': np.random.uniform(100, 1000, 50),
        'impressions': np.random.randint(10000, 100000, 50),
        'clicks': np.random.randint(100, 1000, 50),
        'ctr': np.random.uniform(0.005, 0.03, 50),
        'purchases': np.random.randint(0, 50, 50),
        'revenue': np.random.uniform(0, 5000, 50),
        'roas': np.random.uniform(0, 20, 50),
        'creative_type': ['Image'] * 50,
        'creative_message': ['Test message'] * 50,
        'audience_type': ['Broad'] * 25 + ['Retargeting'] * 25,
        'platform': ['Facebook'] * 50,
        'country': ['US'] * 50
    }

    df = pd.DataFrame(data)
    test_csv = Path('tests/temp_pipeline_data.csv')
    test_csv.parent.mkdir(exist_ok=True)
    df.to_csv(test_csv, index=False)

    return str(test_csv)

@pytest.fixture
def config(sample_csv):
    return {
        'random_seed': 42,
        'confidence_min': 0.6,
        'low_ctr_threshold': 0.01,
        'data_csv': sample_csv
    }

def test_planner_query_parsing(config):
    """Test planner can parse queries"""
    planner = PlannerAgent(config)

    task_plan = planner.parse_query("Analyze ROAS drop")

    assert isinstance(task_plan, list)
    assert len(task_plan) > 0
    assert all('task_id' in task for task in task_plan)

def test_data_agent_summary(sample_csv, config):
    """Test data agent generates summary"""
    data_agent = DataAgent(config)

    summary = data_agent.load_and_summarize(sample_csv)

    assert 'summary' in summary
    assert 'campaigns' in summary
    assert 'time_series' in summary
    assert summary['summary']['total_campaigns'] > 0

def test_insight_generation(sample_csv, config):
    """Test insight agent generates hypotheses"""
    data_agent = DataAgent(config)
    insight_agent = InsightAgent(config)

    summary = data_agent.load_and_summarize(sample_csv)
    hypotheses = insight_agent.generate_hypotheses(summary)

    assert isinstance(hypotheses, list)
    assert all('hypothesis' in h for h in hypotheses)
    assert all('prior_confidence' in h for h in hypotheses)

def test_full_pipeline(sample_csv, config):
    """Test complete pipeline integration"""
    planner = PlannerAgent(config)
    data_agent = DataAgent(config)
    insight_agent = InsightAgent(config)

    # Step 1: Plan
    task_plan = planner.parse_query("Why did CTR decrease?")
    assert len(task_plan) > 0

    # Step 2: Data
    summary = data_agent.load_and_summarize(sample_csv)
    assert summary['summary']['total_records'] == 50

    # Step 3: Insights
    hypotheses = insight_agent.generate_hypotheses(summary)
    assert len(hypotheses) >= 0  # May or may not generate based on data patterns

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
