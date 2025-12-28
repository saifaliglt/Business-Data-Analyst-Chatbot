"""
Marketing Effectiveness Analytics
Campaign ROI, channel comparison, conversion funnel
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class MarketingAnalytics:
    """Marketing campaign and channel effectiveness"""
    
    def __init__(self, campaigns_df: pd.DataFrame, sales_df: pd.DataFrame):
        self.campaigns_df = campaigns_df.copy()
        self.sales_df = sales_df.copy()
        self.sales_df['transaction_date'] = pd.to_datetime(self.sales_df['transaction_date'])
        self.campaigns_df['start_date'] = pd.to_datetime(self.campaigns_df['start_date'])
        self.campaigns_df['end_date'] = pd.to_datetime(self.campaigns_df['end_date'])
    
    def campaign_roi(self, campaign_id: Optional[int] = None) -> pd.DataFrame:
        """Calculate ROI for campaigns"""
        if campaign_id:
            campaigns = self.campaigns_df[self.campaigns_df['campaign_id'] == campaign_id]
        else:
            campaigns = self.campaigns_df.copy()
        
        # ROI is already calculated in campaigns_df, but we can enhance it
        roi_analysis = campaigns[['campaign_id', 'campaign_name', 'campaign_type', 
                                  'cost', 'revenue', 'roi']].copy()
        
        roi_analysis['profit'] = roi_analysis['revenue'] - roi_analysis['cost']
        roi_analysis = roi_analysis.sort_values('roi', ascending=False)
        
        return roi_analysis
    
    def channel_comparison(self) -> pd.DataFrame:
        """Compare performance across marketing channels"""
        channel_perf = self.campaigns_df.groupby('campaign_type').agg({
            'cost': 'sum',
            'revenue': 'sum',
            'campaign_id': 'count'
        }).reset_index()
        
        channel_perf.columns = ['channel', 'total_cost', 'total_revenue', 'campaign_count']
        channel_perf['profit'] = channel_perf['total_revenue'] - channel_perf['total_cost']
        channel_perf['roi'] = ((channel_perf['total_revenue'] - channel_perf['total_cost']) / 
                              channel_perf['total_cost'] * 100)
        channel_perf['avg_campaign_roi'] = channel_perf['roi'] / channel_perf['campaign_count']
        
        channel_perf = channel_perf.sort_values('roi', ascending=False)
        
        return channel_perf
    
    def best_performing_campaigns(self, n: int = 10) -> pd.DataFrame:
        """Get best performing campaigns by ROI"""
        best = self.campaign_roi().head(n)
        return best
    
    def worst_performing_campaigns(self, n: int = 10) -> pd.DataFrame:
        """Get worst performing campaigns by ROI"""
        worst = self.campaign_roi().sort_values('roi', ascending=True).head(n)
        return worst
    
    def conversion_funnel(self, campaign_id: Optional[int] = None) -> Dict:
        """Generate conversion funnel (mocked for MVP)"""
        # In a real system, this would track actual conversions
        # For MVP, we'll simulate based on campaign data
        
        if campaign_id:
            campaign = self.campaigns_df[self.campaigns_df['campaign_id'] == campaign_id]
            if len(campaign) == 0:
                return {'error': f'Campaign {campaign_id} not found'}
            campaign_name = campaign.iloc[0]['campaign_name']
            cost = campaign.iloc[0]['cost']
        else:
            campaign_name = 'All Campaigns'
            cost = self.campaigns_df['cost'].sum()
        
        # Simulated funnel metrics
        # These would come from actual tracking in production
        impressions = int(cost * 100)  # Assume $0.01 per impression
        clicks = int(impressions * 0.05)  # 5% CTR
        leads = int(clicks * 0.20)  # 20% conversion to lead
        conversions = int(leads * 0.15)  # 15% conversion rate
        
        return {
            'campaign': campaign_name,
            'impressions': impressions,
            'clicks': clicks,
            'leads': leads,
            'conversions': conversions,
            'ctr_percent': round((clicks / impressions) * 100, 2),
            'click_to_lead_percent': round((leads / clicks) * 100, 2),
            'lead_to_conversion_percent': round((conversions / leads) * 100, 2),
            'overall_conversion_rate': round((conversions / impressions) * 100, 2)
        }
    
    def campaign_trend_analysis(self) -> pd.DataFrame:
        """Analyze campaign performance trends over time"""
        campaigns = self.campaigns_df.copy()
        campaigns['month'] = campaigns['start_date'].dt.to_period('M')
        
        monthly_perf = campaigns.groupby('month').agg({
            'cost': 'sum',
            'revenue': 'sum',
            'campaign_id': 'count'
        }).reset_index()
        
        monthly_perf.columns = ['month', 'total_cost', 'total_revenue', 'campaign_count']
        monthly_perf['profit'] = monthly_perf['total_revenue'] - monthly_perf['total_cost']
        monthly_perf['roi'] = ((monthly_perf['total_revenue'] - monthly_perf['total_cost']) / 
                              monthly_perf['total_cost'] * 100)
        monthly_perf['month'] = monthly_perf['month'].astype(str)
        
        return monthly_perf
    
    def marketing_efficiency(self) -> Dict:
        """Overall marketing efficiency metrics"""
        total_cost = self.campaigns_df['cost'].sum()
        total_revenue = self.campaigns_df['revenue'].sum()
        total_profit = total_revenue - total_cost
        overall_roi = (total_profit / total_cost * 100) if total_cost > 0 else 0
        
        # Average metrics
        avg_campaign_cost = self.campaigns_df['cost'].mean()
        avg_campaign_revenue = self.campaigns_df['revenue'].mean()
        avg_campaign_roi = self.campaigns_df['roi'].mean()
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'total_campaigns': int(len(self.campaigns_df)),
            'total_marketing_spend': float(round(total_cost, 2)),
            'total_revenue_generated': float(round(total_revenue, 2)),
            'total_profit': float(round(total_profit, 2)),
            'overall_roi_percent': float(round(overall_roi, 2)),
            'avg_campaign_cost': float(round(avg_campaign_cost, 2)),
            'avg_campaign_revenue': float(round(avg_campaign_revenue, 2)),
            'avg_campaign_roi': float(round(avg_campaign_roi, 2))
        }

