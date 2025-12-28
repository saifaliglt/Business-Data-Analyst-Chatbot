"""
Sales & Product Performance Analytics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

class SalesAnalytics:
    """Sales and product performance analytics"""
    
    def __init__(self, sales_df: pd.DataFrame, products_df: pd.DataFrame):
        self.sales_df = sales_df.copy()
        self.products_df = products_df
        self.sales_df['transaction_date'] = pd.to_datetime(self.sales_df['transaction_date'])
    
    def top_products(self, n: int = 10, by: str = 'revenue', 
                     start_date: Optional[str] = None, 
                     end_date: Optional[str] = None) -> pd.DataFrame:
        """Get top N products by revenue or quantity"""
        df = self._filter_by_date(start_date, end_date)
        
        if by == 'revenue':
            result = df.groupby('product_name').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['product_name', 'total_revenue', 'total_quantity', 'transaction_count']
            result = result.sort_values('total_revenue', ascending=False).head(n)
        else:  # by quantity
            result = df.groupby('product_name').agg({
                'quantity': 'sum',
                'total_amount': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['product_name', 'total_quantity', 'total_revenue', 'transaction_count']
            result = result.sort_values('total_quantity', ascending=False).head(n)
        
        return result
    
    def bottom_products(self, n: int = 10, by: str = 'revenue',
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None) -> pd.DataFrame:
        """Get bottom N products by revenue or quantity"""
        df = self._filter_by_date(start_date, end_date)
        
        if by == 'revenue':
            result = df.groupby('product_name').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['product_name', 'total_revenue', 'total_quantity', 'transaction_count']
            result = result.sort_values('total_revenue', ascending=True).head(n)
        else:
            result = df.groupby('product_name').agg({
                'quantity': 'sum',
                'total_amount': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['product_name', 'total_quantity', 'total_revenue', 'transaction_count']
            result = result.sort_values('total_quantity', ascending=True).head(n)
        
        return result
    
    def trend_analysis(self, period: str = 'daily',
                      start_date: Optional[str] = None,
                      end_date: Optional[str] = None) -> pd.DataFrame:
        """Analyze sales trends over time"""
        df = self._filter_by_date(start_date, end_date)
        df = df.set_index('transaction_date')
        
        if period == 'daily':
            result = df.resample('D').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['date', 'revenue', 'quantity', 'transaction_count']
        elif period == 'weekly':
            result = df.resample('W').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['date', 'revenue', 'quantity', 'transaction_count']
        else:  # monthly
            result = df.resample('M').agg({
                'total_amount': 'sum',
                'quantity': 'sum',
                'transaction_id': 'count'
            }).reset_index()
            result.columns = ['date', 'revenue', 'quantity', 'transaction_count']
        
        return result
    
    def growth_analysis(self, period: str = 'weekly') -> Dict:
        """Detect growth and decline patterns"""
        trend_df = self.trend_analysis(period=period)
        
        if len(trend_df) < 2:
            return {'error': 'Insufficient data for growth analysis'}
        
        # Calculate period-over-period growth
        trend_df['revenue_growth'] = trend_df['revenue'].pct_change() * 100
        trend_df['quantity_growth'] = trend_df['quantity'].pct_change() * 100
        
        # Identify significant changes (>15% change)
        significant_growth = trend_df[trend_df['revenue_growth'] > 15]
        significant_decline = trend_df[trend_df['revenue_growth'] < -15]
        
        # Overall trend
        recent_periods = trend_df.tail(4)
        avg_growth = recent_periods['revenue_growth'].mean()
        
        return {
            'average_growth_rate': round(avg_growth, 2),
            'significant_growth_periods': significant_growth[['date', 'revenue', 'revenue_growth']].to_dict('records'),
            'significant_decline_periods': significant_decline[['date', 'revenue', 'revenue_growth']].to_dict('records'),
            'trend': 'growing' if avg_growth > 0 else 'declining'
        }
    
    def category_performance(self, start_date: Optional[str] = None,
                            end_date: Optional[str] = None) -> pd.DataFrame:
        """Analyze performance by category"""
        df = self._filter_by_date(start_date, end_date)
        
        result = df.groupby('category').agg({
            'total_amount': ['sum', 'mean'],
            'quantity': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        result.columns = ['category', 'total_revenue', 'avg_transaction_value', 
                         'total_quantity', 'transaction_count']
        result = result.sort_values('total_revenue', ascending=False)
        
        return result
    
    def store_performance(self, start_date: Optional[str] = None,
                         end_date: Optional[str] = None) -> pd.DataFrame:
        """Analyze performance by store"""
        df = self._filter_by_date(start_date, end_date)
        
        result = df.groupby(['store', 'region']).agg({
            'total_amount': ['sum', 'mean'],
            'quantity': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        result.columns = ['store', 'region', 'total_revenue', 'avg_transaction_value',
                         'total_quantity', 'transaction_count']
        result = result.sort_values('total_revenue', ascending=False)
        
        return result
    
    def underperforming_stores(self, threshold_percentile: float = 0.25,
                              start_date: Optional[str] = None,
                              end_date: Optional[str] = None) -> pd.DataFrame:
        """Identify underperforming stores (bottom percentile)"""
        store_perf = self.store_performance(start_date, end_date)
        
        threshold = store_perf['total_revenue'].quantile(threshold_percentile)
        underperforming = store_perf[store_perf['total_revenue'] <= threshold].copy()
        
        underperforming['performance_gap'] = (
            store_perf['total_revenue'].mean() - underperforming['total_revenue']
        )
        
        return underperforming
    
    def seasonal_comparison(self, period: str = 'month') -> pd.DataFrame:
        """Compare performance across seasons/periods"""
        df = self.sales_df.copy()
        df['period'] = df['transaction_date'].dt.to_period(period)
        
        result = df.groupby('period').agg({
            'total_amount': 'sum',
            'quantity': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        result.columns = ['period', 'revenue', 'quantity', 'transaction_count']
        result['period'] = result['period'].astype(str)
        
        return result
    
    def _filter_by_date(self, start_date: Optional[str] = None,
                       end_date: Optional[str] = None) -> pd.DataFrame:
        """Filter sales data by date range"""
        df = self.sales_df.copy()
        
        if start_date:
            df = df[df['transaction_date'] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df['transaction_date'] <= pd.to_datetime(end_date)]
        
        return df

