import pandas as pd
import numpy as np
from typing import Dict, List
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class EvaluatorAgent:
    def __init__(self, config: Dict):
        self.config = config
    
    def validate_hypotheses(self, hypotheses: List[Dict], data_summary: Dict, raw_data_path: str) -> List[Dict]:
        """
        Validate hypotheses using statistical methods
        """
        # Load raw data for detailed analysis
        df = pd.read_csv(raw_data_path)
        df['date'] = pd.to_datetime(df['date'])
        
        validated = []
        
        for hyp in hypotheses:
            category = hyp.get('category', '')
            
            if 'temporal' in category or 'trend' in category:
                result = self._validate_temporal_trend(hyp, df)
            elif 'divergence' in category or 'gap' in category:
                result = self._validate_segment_divergence(hyp, df)
            elif 'audience' in category:
                result = self._validate_audience(hyp, df)
            elif 'platform' in category:
                result = self._validate_platform(hyp, df)
            elif 'creative' in category:
                result = self._validate_creative(hyp, df)
            else:
                result = self._default_validation(hyp, df)
            
            validated.append(result)
        
        return validated

    def _validate_trend(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Validate performance trend hypothesis"""
        # Simple change-point detection using rolling means
        df_sorted = df.sort_values('date')
        daily_roas = df_sorted.groupby('date')['roas'].mean()

        # Split into recent and earlier periods
        mid_point = len(daily_roas) // 2
        recent = daily_roas.iloc[mid_point:]
        earlier = daily_roas.iloc[:mid_point]

        # T-test
        t_stat, p_value = stats.ttest_ind(recent, earlier)
        effect_size = (recent.mean() - earlier.mean()) / earlier.mean()

        validated = p_value < 0.05
        confidence = 1 - p_value if validated else 0.5

        evidence = f"T-test: t={t_stat:.2f}, p={p_value:.4f}. "
        evidence += f"Recent ROAS: {recent.mean():.2f} vs Earlier: {earlier.mean():.2f}. "
        evidence += f"Effect size: {effect_size:.2%}"

        return {
            **hypothesis,
            "validated": validated,
            "validation_method": "t_test",
            "evidence": evidence,
            "confidence_score": min(confidence, 0.95),
            "statistical_metrics": {
                "p_value": float(p_value),
                "effect_size": float(effect_size),
                "t_statistic": float(t_stat)
            },
            "recommendation": "Monitor trend and investigate root causes" if validated else "Insufficient evidence"
        }

    def _validate_audience(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Validate audience fatigue hypothesis"""
        # Compare CTR across audience types
        audience_groups = df.groupby('audience_type')['ctr'].apply(list)

        if 'Retargeting' in audience_groups and 'Broad' in audience_groups:
            retarget_ctr = audience_groups['Retargeting']
            broad_ctr = audience_groups['Broad']

            t_stat, p_value = stats.ttest_ind(retarget_ctr, broad_ctr)

            validated = p_value < 0.05 and np.mean(retarget_ctr) < np.mean(broad_ctr)
            confidence = 1 - p_value if validated else 0.5

            evidence = f"Retargeting avg CTR: {np.mean(retarget_ctr):.4f} vs Broad: {np.mean(broad_ctr):.4f}. "
            evidence += f"Statistical test: p={p_value:.4f}"

            recommendation = "Refresh retargeting creatives and expand audience pool" if validated else "Continue monitoring"
        else:
            validated = False
            confidence = 0.3
            evidence = "Insufficient audience data for validation"
            recommendation = "Collect more audience-segmented data"

        return {
            **hypothesis,
            "validated": validated,
            "validation_method": "audience_comparison",
            "evidence": evidence,
            "confidence_score": min(confidence, 0.95),
            "statistical_metrics": {
                "p_value": float(p_value) if 'p_value' in locals() else None
            },
            "recommendation": recommendation
        }

    def _validate_platform(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Validate platform performance hypothesis"""
        platform_groups = df.groupby('platform')['roas'].apply(list)

        platforms = list(platform_groups.keys())
        if len(platforms) >= 2:
            group1 = platform_groups[platforms[0]]
            group2 = platform_groups[platforms[1]]

            t_stat, p_value = stats.ttest_ind(group1, group2)

            validated = p_value < 0.05
            confidence = 1 - p_value if validated else 0.5

            evidence = f"{platforms[0]} avg ROAS: {np.mean(group1):.2f} vs {platforms[1]}: {np.mean(group2):.2f}. "
            evidence += f"Difference is {'significant' if validated else 'not significant'} (p={p_value:.4f})"

            recommendation = f"Optimize budget allocation toward {platforms[0] if np.mean(group1) > np.mean(group2) else platforms[1]}" if validated else "Monitor platform performance"
        else:
            validated = False
            confidence = 0.3
            evidence = "Insufficient platform data"
            recommendation = "Collect multi-platform data"

        return {
            **hypothesis,
            "validated": validated,
            "validation_method": "platform_comparison",
            "evidence": evidence,
            "confidence_score": min(confidence, 0.95),
            "statistical_metrics": {
                "p_value": float(p_value) if 'p_value' in locals() else None
            },
            "recommendation": recommendation
        }

    def _validate_creative(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Validate creative underperformance"""
        threshold = self.config.get('low_ctr_threshold', 0.01)

        campaign_ctr = df.groupby('campaign_name')['ctr'].mean()
        low_performers = (campaign_ctr < threshold).sum()

        validated = low_performers > 0
        confidence = 0.85 if validated else 0.3

        evidence = f"{low_performers} campaigns have CTR below {threshold}. "
        evidence += f"Overall avg CTR: {campaign_ctr.mean():.4f}"

        return {
            **hypothesis,
            "validated": validated,
            "validation_method": "threshold_comparison",
            "evidence": evidence,
            "confidence_score": confidence,
            "statistical_metrics": {
                "low_performer_count": int(low_performers),
                "threshold": threshold
            },
            "recommendation": "Implement creative refresh strategy for underperformers"
        }

    def _validate_temporal_trend(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Validate temporal trend hypothesis with statistical rigor"""
        from scipy import stats
        
        # Extract temporal data if available
        temporal_data = hypothesis.get('temporal_data', {})
        
        if not temporal_data:
            return self._default_validation(hypothesis, df)
        
        # Perform statistical test on recent vs earlier periods
        df_sorted = df.sort_values('date')
        
        # Determine metric from category
        if 'roas' in hypothesis['hypothesis'].lower():
            metric = 'roas'
        elif 'ctr' in hypothesis['hypothesis'].lower():
            metric = 'ctr'
        else:
            metric = 'roas'
        
        daily_metric = df_sorted.groupby('date')[metric].mean()
        
        # Split into periods
        window_days = 7
        split_point = len(daily_metric) - window_days
        
        if split_point < window_days:
            return self._default_validation(hypothesis, df)
        
        recent = daily_metric.iloc[split_point:].values
        earlier = daily_metric.iloc[split_point - window_days:split_point].values
        
        # T-test
        t_stat, p_value = stats.ttest_ind(recent, earlier)
        
        # Effect size
        effect_size = (recent.mean() - earlier.mean()) / earlier.std() if earlier.std() > 0 else 0
        
        validated = p_value < 0.05
        confidence = min(1 - p_value, 0.95) if validated else 0.5
        
        pct_change = temporal_data.get('pct_change', 0)
        direction = "increased" if pct_change > 0 else "decreased"
        
        evidence = f"Statistical validation: {metric.upper()} {direction} by {abs(pct_change):.1f}% "
        evidence += f"(t={t_stat:.2f}, p={p_value:.4f}). "
        evidence += f"Recent mean: {temporal_data['recent_mean']:.3f}, Earlier mean: {temporal_data['earlier_mean']:.3f}. "
        evidence += f"Effect size: {effect_size:.2f} {'(large impact)' if abs(effect_size) > 0.8 else '(moderate impact)'}"
        
        recommendation = f"{'Continue current strategy' if pct_change > 0 else 'Implement corrective actions'}: "
        recommendation += "Monitor trend closely and adjust budget allocation, creative rotation, or audience targeting accordingly."
        
        return {
            **hypothesis,
            "validated": validated,
            "validation_method": "temporal_trend_analysis",
            "evidence": evidence,
            "confidence_score": float(confidence),
            "statistical_metrics": {
                "p_value": float(p_value),
                "t_statistic": float(t_stat),
                "effect_size": float(effect_size),
                "pct_change": float(pct_change)
            },
            "recommendation": recommendation
        }
    
    def _validate_segment_divergence(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Validate audience/platform performance divergence"""
        from scipy import stats
        
        segment_data = hypothesis.get('segment_data', {})
        
        if not segment_data:
            return self._default_validation(hypothesis, df)
        
        # Determine segment column and metric
        if 'audience' in hypothesis['category']:
            segment_col = 'audience_type'
            metric = 'ctr'
        elif 'platform' in hypothesis['category']:
            segment_col = 'platform'
            metric = 'roas'
        else:
            return self._default_validation(hypothesis, df)
        
        if segment_col not in df.columns:
            return self._default_validation(hypothesis, df)
        
        # Get best and worst segments
        best_name = segment_data['best_segment']['name']
        worst_name = segment_data['worst_segment']['name']
        
        best_values = df[df[segment_col] == best_name][metric].dropna().values
        worst_values = df[df[segment_col] == worst_name][metric].dropna().values
        
        if len(best_values) < 5 or len(worst_values) < 5:
            return self._default_validation(hypothesis, df)
        
        # Statistical test
        t_stat, p_value = stats.ttest_ind(best_values, worst_values)
        
        validated = p_value < 0.05
        confidence = min(1 - p_value, 0.95) if validated else 0.5
        
        gap_pct = segment_data['gap_percentage']
        
        evidence = f"{worst_name} shows {gap_pct:.1f}% lower {metric.upper()} than {best_name}. "
        evidence += f"Statistical test confirms significant difference (t={t_stat:.2f}, p={p_value:.4f}). "
        evidence += f"{best_name} mean: {segment_data['best_segment']['mean']:.3f}, "
        evidence += f"{worst_name} mean: {segment_data['worst_segment']['mean']:.3f}"
        
        recommendation = f"Reallocate budget from {worst_name} to {best_name}, "
        recommendation += f"or implement targeted optimization for {worst_name} segment."
        
        return {
            **hypothesis,
            "validated": validated,
            "validation_method": "segment_comparison_ttest",
            "evidence": evidence,
            "confidence_score": float(confidence),
            "statistical_metrics": {
                "p_value": float(p_value),
                "t_statistic": float(t_stat),
                "gap_percentage": float(gap_pct)
            },
            "recommendation": recommendation
        }

    def _default_validation(self, hypothesis: Dict, df: pd.DataFrame) -> Dict:
        """Default validation for unknown categories"""
        return {
            **hypothesis,
            "validated": False,
            "validation_method": "none",
            "evidence": "No validation method available",
            "confidence_score": 0.4,
            "statistical_metrics": {},
            "recommendation": "Develop custom validation method"
        }
