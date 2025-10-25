import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from agents.evaluator import EvaluatorAgent

@pytest.fixture
def sample_data():
    """Create sample test data"""
    np.random.seed(42)
    data = {
        'date': pd.date_range('2025-01-01', periods=30),
        'campaign_name': ['Campaign A'] * 15 + ['Campaign B'] * 15,
        'roas': np.concatenate([
            np.random.normal(10, 2, 15),
            np.random.normal(5, 1, 15)
        ]),
        'ctr': np.concatenate([
            np.random.normal(0.02, 0.005, 15),
            np.random.normal(0.008, 0.002, 15)
        ]),
        'platform': ['Facebook'] * 15 + ['Instagram'] * 15,
        'audience_type': ['Broad'] * 10 + ['Retargeting'] * 20,
        'spend': np.random.uniform(100, 1000, 30)
    }
    df = pd.DataFrame(data)

    # Save to temp CSV
    test_csv = Path('tests/temp_test_data.csv')
    test_csv.parent.mkdir(exist_ok=True)
    df.to_csv(test_csv, index=False)

    return str(test_csv)

@pytest.fixture
def config():
    return {
        'random_seed': 42,
        'confidence_min': 0.6,
        'low_ctr_threshold': 0.01
    }

def test_evaluator_initialization(config):
    """Test evaluator agent initialization"""
    evaluator = EvaluatorAgent(config)
    assert evaluator.config == config

def test_validate_trend_hypothesis(sample_data, config):
    """Test trend validation"""
    evaluator = EvaluatorAgent(config)

    hypothesis = {
        'id': 'H1',
        'hypothesis': 'ROAS changed over time',
        'category': 'performance_trend',
        'prior_confidence': 0.7
    }

    result = evaluator._validate_trend(hypothesis, pd.read_csv(sample_data))

    assert 'validated' in result
    assert 'confidence_score' in result
    assert 'evidence' in result
    assert result['confidence_score'] >= 0
    assert result['confidence_score'] <= 1

def test_validate_platform_hypothesis(sample_data, config):
    """Test platform validation"""
    evaluator = EvaluatorAgent(config)

    hypothesis = {
        'id': 'H2',
        'hypothesis': 'Platform performance differs',
        'category': 'platform_shift',
        'prior_confidence': 0.65
    }

    result = evaluator._validate_platform(hypothesis, pd.read_csv(sample_data))

    assert 'validated' in result
    assert 'validation_method' in result
    assert result['validation_method'] == 'platform_comparison'

def test_validate_hypotheses_full(sample_data, config):
    """Test full hypothesis validation"""
    evaluator = EvaluatorAgent(config)

    hypotheses = [
        {
            'id': 'H1',
            'hypothesis': 'Test hypothesis 1',
            'category': 'performance_trend',
            'prior_confidence': 0.7
        },
        {
            'id': 'H2',
            'hypothesis': 'Test hypothesis 2',
            'category': 'creative_underperformance',
            'prior_confidence': 0.8
        }
    ]

    results = evaluator.validate_hypotheses(hypotheses, {}, sample_data)

    assert len(results) == 2
    assert all('confidence_score' in r for r in results)
    assert all('validated' in r for r in results)

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
