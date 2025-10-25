import pandas as pd
import numpy as np
from typing import List, Tuple, Dict

def detect_change_points(time_series: List[float], dates: List[str] = None) -> List[Tuple[int, float]]:
    """
    Simple change-point detection using rolling statistics
    Returns list of (index, magnitude) tuples
    """
    if len(time_series) < 10:
        return []
    
    ts = pd.Series(time_series)
    rolling_mean = ts.rolling(window=3).mean()
    rolling_std = ts.rolling(window=3).std()
    
    # Detect points where value deviates significantly from rolling mean
    z_scores = np.abs((ts - rolling_mean) / (rolling_std + 1e-6))
    
    change_points = []
    for i, z in enumerate(z_scores):
        if z > 2.0 and i > 3:  # More than 2 std deviations
            change_points.append((i, float(z)))
    
    return change_points

def calculate_effect_size(group1: List[float], group2: List[float]) -> float:
    """Calculate Cohen's d effect size"""
    mean1, mean2 = np.mean(group1), np.mean(group2)
    std1, std2 = np.std(group1), np.std(group2)
    
    pooled_std = np.sqrt((std1**2 + std2**2) / 2)
    
    if pooled_std == 0:
        return 0.0
    
    return (mean1 - mean2) / pooled_std

def detect_temporal_trend(df: pd.DataFrame, metric: str = 'roas', window_days: int = 7) -> Dict:
    """
    Detect temporal trends in a metric over time
    Returns trend analysis dictionary
    """
    if 'date' not in df.columns:
        return {}
    
    df_sorted = df.sort_values('date').copy()
    df_sorted['date'] = pd.to_datetime(df_sorted['date'])
    
    # Aggregate by date
    daily_metric = df_sorted.groupby('date')[metric].mean()
    
    if len(daily_metric) < window_days * 2:
        return {}
    
    # Split into recent and earlier periods
    split_point = len(daily_metric) - window_days
    recent_period = daily_metric.iloc[split_point:]
    earlier_period = daily_metric.iloc[split_point - window_days:split_point]
    
    recent_mean = recent_period.mean()
    earlier_mean = earlier_period.mean()
    
    # Calculate percentage change
    pct_change = ((recent_mean - earlier_mean) / earlier_mean) * 100 if earlier_mean != 0 else 0
    
    # Detect change points
    change_points = detect_change_points(daily_metric.tolist(), daily_metric.index.strftime('%Y-%m-%d').tolist())
    
    return {
        'recent_mean': float(recent_mean),
        'earlier_mean': float(earlier_mean),
        'pct_change': float(pct_change),
        'trend_direction': 'increasing' if pct_change > 0 else 'decreasing',
        'change_points': change_points,
        'recent_period_start': recent_period.index[0].strftime('%Y-%m-%d'),
        'earlier_period_start': earlier_period.index[0].strftime('%Y-%m-%d')
    }

def analyze_segment_performance(df: pd.DataFrame, segment_col: str, metric: str = 'ctr') -> Dict:
    """
    Compare performance across segments (audience_type, platform, etc.)
    """
    if segment_col not in df.columns:
        return {}
    
    segment_stats = df.groupby(segment_col).agg({
        metric: ['mean', 'std', 'count']
    }).reset_index()
    
    segment_stats.columns = [segment_col, 'mean', 'std', 'count']
    
    # Find best and worst performing segments
    best_segment = segment_stats.loc[segment_stats['mean'].idxmax()]
    worst_segment = segment_stats.loc[segment_stats['mean'].idxmin()]
    
    # Calculate performance gap
    gap_pct = ((best_segment['mean'] - worst_segment['mean']) / worst_segment['mean']) * 100
    
    return {
        'best_segment': {
            'name': best_segment[segment_col],
            'mean': float(best_segment['mean']),
            'std': float(best_segment['std'])
        },
        'worst_segment': {
            'name': worst_segment[segment_col],
            'mean': float(worst_segment['mean']),
            'std': float(worst_segment['std'])
        },
        'gap_percentage': float(gap_pct),
        'all_segments': segment_stats.to_dict('records')
    }