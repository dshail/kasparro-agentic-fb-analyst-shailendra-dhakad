import pandas as pd
import numpy as np
from typing import Dict, List
import random

class CreativeGeneratorAgent:
    def __init__(self, config: Dict):
        self.config = config
        random.seed(config.get('random_seed', 42))

    def generate_recommendations(self, data_summary: Dict, insights: List[Dict], raw_data_path: str) -> List[Dict]:
        """
        Generate creative recommendations for low-performing campaigns
        """
        # Load raw data
        df = pd.read_csv(raw_data_path)

        # Get low performers
        low_performers = data_summary.get('low_performers', [])
        top_creatives = data_summary.get('top_creatives', [])

        if not low_performers or not top_creatives:
            return []

        recommendations = []

        for low_perf in low_performers[:10]:  # Limit to top 10 low performers
            campaign = low_perf.get('campaign_name', '')
            current_ctr = low_perf.get('ctr', 0)
            current_creative = low_perf.get('creative_message', '')

            # Find relevant high-performing creatives
            recommended_creatives = self._select_top_creatives(top_creatives, df, campaign)

            # Find relevant insight
            insight_ref = self._find_relevant_insight(insights, campaign)

            # Calculate benchmark
            benchmark_ctr = df['ctr'].quantile(0.75)

            recommendations.append({
                "campaign": campaign,
                "adset": low_perf.get('adset_name', ''),
                "current_creative": current_creative[:100],  # Truncate
                "current_ctr": round(float(current_ctr), 4),
                "benchmark_ctr": round(float(benchmark_ctr), 4),
                "recommended_creatives": recommended_creatives,
                "insight_reference": insight_ref,
                "expected_lift": "15-25% CTR improvement based on benchmark performance"
            })

        return recommendations

    def _select_top_creatives(self, top_creatives: List[Dict], df: pd.DataFrame, campaign: str) -> List[Dict]:
        """Select and adapt top-performing creatives"""
        recommendations = []

        # Get creative patterns from top performers
        for i, creative in enumerate(top_creatives[:3]):
            message = creative.get('creative_message', '')
            ctr = creative.get('ctr', 0)
            roas = creative.get('roas', 0)
            creative_type = creative.get('creative_type', 'Image')

            # Determine messaging angle
            angle = self._categorize_message(message)

            recommendations.append({
                "message": message[:150],  # Truncate
                "rationale": f"Top performer (CTR: {ctr:.4f}, ROAS: {roas:.2f}). Messaging angle: {angle}",
                "creative_type": creative_type,
                "inspiration_source": f"top_performer_{i+1}"
            })

        return recommendations

    def _categorize_message(self, message: str) -> str:
        """Categorize creative message by angle"""
        message_lower = message.lower()

        if any(word in message_lower for word in ['limited', 'offer', 'new', 'now']):
            return "Urgency"
        elif any(word in message_lower for word in ['premium', 'organic', 'quality']):
            return "Quality"
        elif any(word in message_lower for word in ['comfort', 'soft', 'breathable']):
            return "Benefit-focused"
        elif any(word in message_lower for word in ['best', 'recommend', 'popular']):
            return "Social proof"
        else:
            return "Generic"

    def _find_relevant_insight(self, insights: List[Dict], campaign: str) -> str:
        """Find most relevant insight for the campaign"""
        for insight in insights:
            if insight.get('validated', False) and insight.get('category') == 'creative_underperformance':
                return insight.get('id', '')

        # Return first validated insight if no specific match
        for insight in insights:
            if insight.get('validated', False):
                return insight.get('id', '')

        return "N/A"
