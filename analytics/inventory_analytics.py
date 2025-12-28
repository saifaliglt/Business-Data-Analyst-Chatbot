"""
Inventory Signals Analytics
Overstock/understock detection, slow-moving items, demand forecasting
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class InventoryAnalytics:
    """Inventory management and signals"""
    
    def __init__(self, inventory_df: pd.DataFrame, sales_df: pd.DataFrame):
        self.inventory_df = inventory_df.copy()
        self.sales_df = sales_df.copy()
        self.sales_df['transaction_date'] = pd.to_datetime(self.sales_df['transaction_date'])
    
    def overstock_items(self) -> pd.DataFrame:
        """Identify overstocked items"""
        overstock = self.inventory_df[self.inventory_df['is_overstock'] == True].copy()
        overstock = overstock.sort_values('current_stock', ascending=False)
        
        return overstock[['product_name', 'category', 'store', 'current_stock', 
                         'max_capacity', 'days_of_supply']]
    
    def understock_items(self) -> pd.DataFrame:
        """Identify understocked items"""
        understock = self.inventory_df[self.inventory_df['is_understock'] == True].copy()
        understock = understock.sort_values('current_stock', ascending=True)
        
        return understock[['product_name', 'category', 'store', 'current_stock', 
                          'reorder_point', 'days_of_supply']]
    
    def slow_moving_items(self, threshold_days: int = 30) -> pd.DataFrame:
        """Identify slow-moving SKUs"""
        slow_moving = self.inventory_df[
            (self.inventory_df['is_slow_moving'] == True) |
            (self.inventory_df['days_of_supply'] > threshold_days)
        ].copy()
        
        slow_moving = slow_moving.sort_values('days_of_supply', ascending=False)
        
        return slow_moving[['product_name', 'category', 'store', 'current_stock', 
                           'avg_daily_sales', 'days_of_supply']]
    
    def inventory_health_summary(self) -> Dict:
        """Get overall inventory health summary"""
        total_items = len(self.inventory_df)
        overstock_count = self.inventory_df['is_overstock'].sum()
        understock_count = self.inventory_df['is_understock'].sum()
        slow_moving_count = self.inventory_df['is_slow_moving'].sum()
        
        # Calculate total inventory value (simplified)
        total_stock_value = (self.inventory_df['current_stock'] * 50).sum()  # Assume avg $50 per unit
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'total_skus': int(total_items),
            'overstock_count': int(overstock_count),
            'understock_count': int(understock_count),
            'slow_moving_count': int(slow_moving_count),
            'healthy_count': int(total_items - overstock_count - understock_count - slow_moving_count),
            'overstock_percent': float(round((overstock_count / total_items) * 100, 2)),
            'understock_percent': float(round((understock_count / total_items) * 100, 2)),
            'estimated_total_value': float(round(total_stock_value, 2))
        }
    
    def demand_forecast(self, product_name: Optional[str] = None,
                       store: Optional[str] = None, days: int = 7) -> Dict:
        """Simple demand forecasting using moving average"""
        # Filter sales data
        forecast_sales = self.sales_df.copy()
        
        if product_name:
            forecast_sales = forecast_sales[forecast_sales['product_name'] == product_name]
        if store:
            forecast_sales = forecast_sales[forecast_sales['store'] == store]
        
        if len(forecast_sales) == 0:
            return {'error': 'No sales data available for forecast'}
        
        # Calculate daily sales
        forecast_sales['date'] = forecast_sales['transaction_date'].dt.date
        daily_sales = forecast_sales.groupby('date')['quantity'].sum()
        
        # Use moving average (last 7 days)
        window = min(7, len(daily_sales))
        if window == 0:
            return {'error': 'Insufficient data for forecast'}
        
        avg_daily_demand = daily_sales.tail(window).mean()
        
        # Forecast for next N days
        forecasted_demand = avg_daily_demand * days
        
        # Get current stock if available
        inventory_filter = self.inventory_df.copy()
        if product_name:
            inventory_filter = inventory_filter[inventory_filter['product_name'] == product_name]
        if store:
            inventory_filter = inventory_filter[inventory_filter['store'] == store]
        
        current_stock = inventory_filter['current_stock'].sum() if len(inventory_filter) > 0 else 0
        
        # Calculate days of supply
        days_of_supply = current_stock / avg_daily_demand if avg_daily_demand > 0 else 0
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'product_name': product_name or 'All',
            'store': store or 'All',
            'forecast_period_days': int(days),
            'avg_daily_demand': float(round(avg_daily_demand, 2)),
            'forecasted_demand': float(round(forecasted_demand, 2)),
            'current_stock': int(current_stock),
            'projected_days_of_supply': float(round(days_of_supply, 1)),
            'reorder_needed': bool(days_of_supply < 7)
        }
    
    def store_inventory_comparison(self) -> pd.DataFrame:
        """Compare inventory levels across stores"""
        store_inv = self.inventory_df.groupby('store').agg({
            'current_stock': 'sum',
            'is_overstock': 'sum',
            'is_understock': 'sum',
            'is_slow_moving': 'sum'
        }).reset_index()
        
        store_inv.columns = ['store', 'total_stock', 'overstock_count', 
                            'understock_count', 'slow_moving_count']
        
        store_inv = store_inv.sort_values('total_stock', ascending=False)
        
        return store_inv
    
    def category_inventory_analysis(self) -> pd.DataFrame:
        """Analyze inventory by category"""
        category_inv = self.inventory_df.groupby('category').agg({
            'current_stock': 'sum',
            'is_overstock': 'sum',
            'is_understock': 'sum',
            'avg_daily_sales': 'mean'
        }).reset_index()
        
        category_inv.columns = ['category', 'total_stock', 'overstock_count', 
                                'understock_count', 'avg_daily_sales']
        
        category_inv = category_inv.sort_values('total_stock', ascending=False)
        
        return category_inv

