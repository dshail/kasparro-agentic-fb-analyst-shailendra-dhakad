import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List
import json

class DataAgent:
    def __init__(self, config: Dict):
        self.config = config

    def load_and_summarize(self, csv_path: str, user_query: str = "") -> Dict:
        """
        Load dataset and create comprehensive summary
        """
        df = pd.read_csv(csv_path)

        # Convert date to datetime
        df['date'] = pd.to_datetime(df['date'])

        summary = {
            "summary": {
                "total_spend": float(df['spend'].sum()),
                "total_campaigns": int(df['campaign_name'].nunique()),
                "date_range": [
                    df['date'].min().strftime('%Y-%m-%d'),
                    df['date'].max().strftime('%Y-%m-%d')
                ],
                "avg_roas": float(df['roas'].mean()),
                "avg_ctr": float(df['ctr'].mean()),
                "total_records": len(df)
            },
            "campaigns": self._get_campaign_stats(df),
            "platform_stats": self._get_platform_stats(df),
            "audience_stats": self._get_audience_stats(df),
            "time_series": self._get_time_series(df),
            "top_creatives": self._get_top_creatives(df),
            "low_performers": self._get_low_performers(df)
        }

        return summary

    def _get_campaign_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Campaign-level aggregates"""
        campaign_stats = df.groupby('campaign_name').agg({
            'spend': 'sum',
            'roas': 'mean',
            'ctr': 'mean',
            'revenue': 'sum',
            'purchases': 'sum'
        }).reset_index()

        return campaign_stats.to_dict('records')

    def _get_platform_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Platform-level aggregates"""
        platform_stats = df.groupby('platform').agg({
            'roas': ['mean', 'std'],
            'ctr': 'mean',
            'spend': 'sum'
        }).reset_index()

        platform_stats.columns = ['platform', 'avg_roas', 'std_roas', 'avg_ctr', 'total_spend']
        platform_stats['spend_share'] = platform_stats['total_spend'] / platform_stats['total_spend'].sum()

        return platform_stats.to_dict('records')

    def _get_audience_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Audience-level aggregates"""
        audience_stats = df.groupby('audience_type').agg({
            'roas': 'mean',
            'ctr': 'mean',
            'spend': 'sum'
        }).reset_index()

        return audience_stats.to_dict('records')

    def _get_time_series(self, df: pd.DataFrame) -> List[Dict]:
        """Daily time series"""
        time_series = df.groupby('date').agg({
            'roas': 'mean',
            'ctr': 'mean',
            'spend': 'sum',
            'revenue': 'sum'
        }).reset_index()

        time_series['date'] = time_series['date'].dt.strftime('%Y-%m-%d')
        return time_series.to_dict('records')

    def _get_top_creatives(self, df: pd.DataFrame, n: int = 5) -> List[Dict]:
        """Top performing creatives by CTR"""
        top_creatives = df.groupby('creative_message').agg({
            'ctr': 'mean',
            'roas': 'mean',
            'impressions': 'sum',
            'creative_type': 'first'
        }).reset_index().sort_values('ctr', ascending=False).head(n)

        return top_creatives.to_dict('records')

    def _get_low_performers(self, df: pd.DataFrame) -> List[Dict]:
        """Campaigns with low CTR"""
        threshold = self.config.get('low_ctr_threshold', 0.01)

        low_perf = df.groupby(['campaign_name', 'adset_name']).agg({
            'ctr': 'mean',
            'roas': 'mean',
            'creative_message': 'first'
        }).reset_index()

        low_perf = low_perf[low_perf['ctr'] < threshold]
        low_perf['reason'] = f'CTR below threshold ({threshold})'

        return low_perf.to_dict('records')
