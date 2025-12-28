"""
Customer Behavior Analytics
RFM segmentation, churn risk, customer value analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class CustomerAnalytics:
    """Customer behavior and segmentation analytics"""
    
    def __init__(self, customers_df: pd.DataFrame, sales_df: pd.DataFrame):
        self.customers_df = customers_df.copy()
        self.sales_df = sales_df.copy()
        self.sales_df['transaction_date'] = pd.to_datetime(self.sales_df['transaction_date'])
    
    def rfm_segmentation(self) -> pd.DataFrame:
        """Get RFM segmentation analysis"""
        # RFM is already calculated in customer data, but we can enhance it
        rfm = self.customers_df[['customer_id', 'recency_days', 'frequency', 
                                 'monetary_value', 'segment']].copy()
        
        # Add RFM scores (1-5 scale)
        rfm['recency_score'] = pd.qcut(rfm['recency_days'], q=5, labels=[5,4,3,2,1], duplicates='drop')
        rfm['frequency_score'] = pd.qcut(rfm['frequency'], q=5, labels=[1,2,3,4,5], duplicates='drop')
        rfm['monetary_score'] = pd.qcut(rfm['monetary_value'], q=5, labels=[1,2,3,4,5], duplicates='drop')
        
        return rfm
    
    def high_value_customers(self, n: int = 20, 
                            min_monetary: Optional[float] = None) -> pd.DataFrame:
        """Identify high-value customers"""
        if min_monetary:
            high_value = self.customers_df[
                self.customers_df['monetary_value'] >= min_monetary
            ].copy()
        else:
            high_value = self.customers_df.nlargest(n, 'monetary_value').copy()
        
        high_value = high_value.sort_values('monetary_value', ascending=False)
        return high_value[['customer_id', 'monetary_value', 'frequency', 
                          'recency_days', 'segment']]
    
    def new_vs_returning(self, days_threshold: int = 30) -> Dict:
        """Compare new vs returning customers"""
        # New customers: registered in last N days
        recent_date = datetime.now() - timedelta(days=days_threshold)
        self.customers_df['registration_date'] = pd.to_datetime(self.customers_df['registration_date'])
        
        new_customers = self.customers_df[
            self.customers_df['registration_date'] >= recent_date
        ]
        
        returning_customers = self.customers_df[
            self.customers_df['registration_date'] < recent_date
        ]
        
        # Calculate metrics
        new_customer_revenue = self.sales_df[
            self.sales_df['customer_id'].isin(new_customers['customer_id'])
        ]['total_amount'].sum()
        
        returning_customer_revenue = self.sales_df[
            self.sales_df['customer_id'].isin(returning_customers['customer_id'])
        ]['total_amount'].sum()
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'new_customers': {
                'count': int(len(new_customers)),
                'total_revenue': float(round(new_customer_revenue, 2)),
                'avg_revenue_per_customer': float(round(new_customer_revenue / len(new_customers) if len(new_customers) > 0 else 0, 2))
            },
            'returning_customers': {
                'count': int(len(returning_customers)),
                'total_revenue': float(round(returning_customer_revenue, 2)),
                'avg_revenue_per_customer': float(round(returning_customer_revenue / len(returning_customers) if len(returning_customers) > 0 else 0, 2))
            }
        }
    
    def churn_risk_scoring(self) -> pd.DataFrame:
        """Calculate churn risk scores for customers"""
        churn_risk = self.customers_df.copy()
        
        # Simple churn risk scoring based on RFM
        # High recency (not purchased recently) = higher risk
        # Low frequency = higher risk
        # Low monetary = higher risk
        
        # Normalize scores (0-100 scale)
        max_recency = churn_risk['recency_days'].max()
        max_frequency = churn_risk['frequency'].max()
        max_monetary = churn_risk['monetary_value'].max()
        
        churn_risk['churn_risk_score'] = (
            (churn_risk['recency_days'] / max_recency) * 40 +  # Recency weight: 40%
            (1 - churn_risk['frequency'] / max_frequency) * 30 +  # Frequency weight: 30%
            (1 - churn_risk['monetary_value'] / max_monetary) * 30  # Monetary weight: 30%
        ) * 100
        
        # Categorize risk levels
        churn_risk['risk_level'] = pd.cut(
            churn_risk['churn_risk_score'],
            bins=[0, 30, 60, 100],
            labels=['Low', 'Medium', 'High']
        )
        
        return churn_risk[['customer_id', 'churn_risk_score', 'risk_level', 
                          'recency_days', 'frequency', 'monetary_value']].sort_values(
            'churn_risk_score', ascending=False
        )
    
    def segment_growth(self, segment: Optional[str] = None) -> Dict:
        """Analyze growth by customer segment"""
        if segment:
            segment_customers = self.customers_df[
                self.customers_df['segment'] == segment
            ]
        else:
            segment_customers = self.customers_df
        
        # Get sales for this segment
        segment_sales = self.sales_df[
            self.sales_df['customer_id'].isin(segment_customers['customer_id'])
        ]
        
        # Calculate growth over time (weekly)
        segment_sales['week'] = segment_sales['transaction_date'].dt.to_period('W')
        weekly_revenue = segment_sales.groupby('week')['total_amount'].sum()
        
        if len(weekly_revenue) < 2:
            return {'error': 'Insufficient data for growth analysis'}
        
        growth_rate = weekly_revenue.pct_change().mean() * 100
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'segment': segment or 'All',
            'customer_count': int(len(segment_customers)),
            'total_revenue': float(round(segment_sales['total_amount'].sum(), 2)),
            'avg_weekly_growth_rate': float(round(growth_rate, 2)),
            'trend': 'growing' if growth_rate > 0 else 'declining'
        }
    
    def customer_lifetime_value(self) -> pd.DataFrame:
        """Estimate customer lifetime value"""
        clv = self.customers_df.copy()
        
        # Simple CLV calculation: Average transaction value * Frequency * Expected lifespan
        # Expected lifespan based on recency (customers who purchase recently likely to continue)
        
        avg_transaction_value = self.sales_df.groupby('customer_id')['total_amount'].mean()
        clv = clv.merge(avg_transaction_value.rename('avg_transaction_value'), 
                       left_on='customer_id', right_index=True, how='left')
        
        # Expected lifespan (months) - inverse relationship with recency
        clv['expected_lifespan_months'] = np.maximum(1, 12 - (clv['recency_days'] / 30))
        
        # CLV = Avg Transaction Value * Frequency * Expected Lifespan
        clv['estimated_clv'] = (
            clv['avg_transaction_value'] * 
            clv['frequency'] * 
            clv['expected_lifespan_months']
        )
        
        return clv[['customer_id', 'estimated_clv', 'avg_transaction_value', 
                   'frequency', 'expected_lifespan_months']].sort_values(
            'estimated_clv', ascending=False
        )

