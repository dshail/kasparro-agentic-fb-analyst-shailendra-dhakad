import json
import pandas as pd
from typing import Dict, List
import sys
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.stats_utils import detect_temporal_trend, analyze_segment_performance

class InsightAgent:
    def __init__(self, config: Dict):
        self.config = config
        
    def generate_hypotheses(self, data_summary: Dict, raw_data_path: str = None) -> List[Dict]:
        """
        Generate multiple hypotheses based on data patterns
        Enhanced with temporal trend analysis
        """
        hypotheses = []
        
        # Load raw data for advanced analysis
        if raw_data_path and Path(raw_data_path).exists():
            df = pd.read_csv(raw_data_path)
            df['date'] = pd.to_datetime(df['date'])
        else:
            df = None
        
        # === HYPOTHESIS 1: Temporal ROAS Trend ===
        if df is not None and len(df) > 14:
            roas_trend = detect_temporal_trend(df, metric='roas', window_days=7)
            
            if roas_trend and abs(roas_trend['pct_change']) > 0:
                trend_word = "increased" if roas_trend['pct_change'] > 0 else "decreased"
                
                hypotheses.append({
                    "id": "H1",
                    "hypothesis": f"ROAS {trend_word} by {abs(roas_trend['pct_change']):.1f}% in recent 7-day period",
                    "rationale": f"Recent 7-day avg ROAS: {roas_trend['recent_mean']:.2f} vs prior 7-day: {roas_trend['earlier_mean']:.2f}. "
                                f"Trend detected from {roas_trend['earlier_period_start']} to {roas_trend['recent_period_start']}.",
                    "category": "temporal_performance_trend",
                    "required_evidence": "Time-series analysis, change-point detection, statistical significance test",
                    "prior_confidence": 0.75,
                    "potential_drivers": ["budget_change", "seasonal_effect", "creative_fatigue", "audience_saturation"],
                    "temporal_data": roas_trend
                })
        
        # === HYPOTHESIS 2: Audience Performance Divergence ===
        if df is not None and 'audience_type' in df.columns:
            audience_analysis = analyze_segment_performance(df, 'audience_type', 'ctr')
            
            if audience_analysis and audience_analysis['gap_percentage'] > 0:
                best = audience_analysis['best_segment']
                worst = audience_analysis['worst_segment']
                
                hypotheses.append({
                    "id": "H2",
                    "hypothesis": f"{worst['name']} audience shows {audience_analysis['gap_percentage']:.1f}% lower CTR than {best['name']}",
                    "rationale": f"{worst['name']} CTR: {worst['mean']:.4f} vs {best['name']}: {best['mean']:.4f}. "
                                f"This suggests potential audience fatigue or creative mismatch in {worst['name']} segment.",
                    "category": "audience_performance_divergence",
                    "required_evidence": "Audience-level CTR comparison, frequency analysis, engagement metrics",
                    "prior_confidence": 0.72,
                    "potential_drivers": ["audience_fatigue", "creative_mismatch", "audience_saturation", "targeting_precision"],
                    "segment_data": audience_analysis
                })
        
        # === HYPOTHESIS 3: Platform Performance Gap ===
        if df is not None and 'platform' in df.columns:
            platform_analysis = analyze_segment_performance(df, 'platform', 'roas')

            if platform_analysis and platform_analysis['gap_percentage'] > 0:
                best = platform_analysis['best_segment']
                worst = platform_analysis['worst_segment']
                
                hypotheses.append({
                    "id": "H3",
                    "hypothesis": f"{worst['name']} underperforming {best['name']} by {platform_analysis['gap_percentage']:.1f}% on ROAS",
                    "rationale": f"{best['name']} avg ROAS: {best['mean']:.2f} vs {worst['name']}: {worst['mean']:.2f}. "
                                f"Platform-specific optimization needed.",
                    "category": "platform_performance_gap",
                    "required_evidence": "Platform-level ROAS trends, delivery metrics, creative format analysis",
                    "prior_confidence": 0.68,
                    "potential_drivers": ["algorithm_change", "creative_format_mismatch", "audience_behavior", "bid_strategy"],
                    "segment_data": platform_analysis
                })
        
        # === HYPOTHESIS 4: Temporal CTR Trend ===
        if df is not None and len(df) > 14:
            ctr_trend = detect_temporal_trend(df, metric='ctr', window_days=7)

            if ctr_trend and abs(ctr_trend['pct_change']) > 0:
                trend_word = "improved" if ctr_trend['pct_change'] > 0 else "declined"
                
                hypotheses.append({
                    "id": "H4",
                    "hypothesis": f"CTR {trend_word} by {abs(ctr_trend['pct_change']):.1f}% indicating creative {'effectiveness' if ctr_trend['pct_change'] > 0 else 'fatigue'}",
                    "rationale": f"Recent CTR: {ctr_trend['recent_mean']:.4f} vs earlier: {ctr_trend['earlier_mean']:.4f}. "
                                f"{'Positive momentum' if ctr_trend['pct_change'] > 0 else 'Declining engagement'} detected.",
                    "category": "creative_engagement_trend",
                    "required_evidence": "CTR time-series, creative rotation analysis, frequency caps",
                    "prior_confidence": 0.70,
                    "potential_drivers": ["creative_fatigue", "message_saturation", "audience_response", "ad_frequency"],
                    "temporal_data": ctr_trend
                })
        
        # === HYPOTHESIS 5: Low Performer Identification ===
        low_performers = data_summary.get('low_performers', [])
        if len(low_performers) > 0:
            low_perf_count = len(low_performers)
            threshold = self.config.get('low_ctr_threshold', 0.01)
            
            hypotheses.append({
                "id": f"H{len(hypotheses) + 1}",
                "hypothesis": f"{low_perf_count} campaigns have CTR below threshold, requiring creative refresh",
                "rationale": f"Identified {low_perf_count} campaigns with CTR < {threshold}. "
                            f"These represent immediate optimization opportunities with data-grounded creative recommendations available.",
                "category": "creative_underperformance",
                "required_evidence": "Campaign-level CTR analysis, creative performance benchmarks, A/B test readiness",
                "prior_confidence": 0.82,
                "potential_drivers": ["weak_messaging", "audience_mismatch", "creative_fatigue", "poor_targeting"],
                "low_performer_count": low_perf_count
            })
        
        # Sort by confidence
        hypotheses.sort(key=lambda x: x['prior_confidence'], reverse=True)
        
        return hypotheses
    
    def reflect(self, hypotheses: List[Dict]) -> bool:
        """Check if hypotheses meet quality threshold"""
        if not hypotheses:
            return False
        
        avg_confidence = sum(h['prior_confidence'] for h in hypotheses) / len(hypotheses)
        return avg_confidence >= self.config.get('confidence_min', 0.6)
