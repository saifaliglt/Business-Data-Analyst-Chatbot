"""
Promotion & Basket Analysis
Product associations, basket analysis, promotion impact
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from itertools import combinations
from collections import Counter

class PromotionAnalytics:
    """Promotion and basket analysis"""
    
    def __init__(self, sales_df: pd.DataFrame):
        self.sales_df = sales_df.copy()
        self.sales_df['transaction_date'] = pd.to_datetime(self.sales_df['transaction_date'])
    
    def products_bought_together(self, min_support: int = 5) -> List[Dict]:
        """Find products frequently bought together (market basket analysis)"""
        # Group products by transaction
        transaction_products = self.sales_df.groupby('transaction_id')['product_name'].apply(list)
        
        # Find product pairs
        product_pairs = []
        for products in transaction_products:
            if len(products) > 1:
                # Get all pairs in this transaction
                pairs = list(combinations(set(products), 2))
                product_pairs.extend(pairs)
        
        # Count pair frequencies
        pair_counts = Counter(product_pairs)
        
        # Filter by minimum support
        frequent_pairs = [
            {
                'product_1': pair[0],
                'product_2': pair[1],
                'frequency': count,
                'support_percent': round((count / len(transaction_products)) * 100, 2)
            }
            for pair, count in pair_counts.items()
            if count >= min_support
        ]
        
        # Sort by frequency
        frequent_pairs.sort(key=lambda x: x['frequency'], reverse=True)
        
        return frequent_pairs[:20]  # Top 20 pairs
    
    def basket_analysis(self) -> Dict:
        """Analyze basket size and value"""
        basket_stats = self.sales_df.groupby('transaction_id').agg({
            'quantity': 'sum',
            'total_amount': 'sum',
            'product_name': 'count'
        }).reset_index()
        
        basket_stats.columns = ['transaction_id', 'basket_quantity', 'basket_value', 'unique_products']
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'avg_basket_size': float(round(basket_stats['basket_quantity'].mean(), 2)),
            'avg_basket_value': float(round(basket_stats['basket_value'].mean(), 2)),
            'avg_unique_products': float(round(basket_stats['unique_products'].mean(), 2)),
            'median_basket_value': float(round(basket_stats['basket_value'].median(), 2)),
            'max_basket_value': float(round(basket_stats['basket_value'].max(), 2)),
            'min_basket_value': float(round(basket_stats['basket_value'].min(), 2))
        }
    
    def promotion_impact(self, promotion_id: Optional[int] = None,
                        days_before: int = 7, days_after: int = 7) -> Dict:
        """Analyze promotion impact (before vs after)"""
        if promotion_id:
            promo_sales = self.sales_df[self.sales_df['promotion_id'] == promotion_id]
            if len(promo_sales) == 0:
                return {'error': f'No sales found for promotion {promotion_id}'}
            
            promo_start = promo_sales['transaction_date'].min()
            promo_end = promo_sales['transaction_date'].max()
        else:
            # Analyze all promotions
            promo_sales = self.sales_df[self.sales_df['promotion_id'].notna()]
            if len(promo_sales) == 0:
                return {'error': 'No promotion data available'}
            
            promo_start = promo_sales['transaction_date'].min()
            promo_end = promo_sales['transaction_date'].max()
        
        # Before period
        before_start = promo_start - pd.Timedelta(days=days_before)
        before_sales = self.sales_df[
            (self.sales_df['transaction_date'] >= before_start) &
            (self.sales_df['transaction_date'] < promo_start)
        ]
        
        # During promotion
        during_sales = promo_sales[
            (promo_sales['transaction_date'] >= promo_start) &
            (promo_sales['transaction_date'] <= promo_end)
        ]
        
        # After period
        after_end = promo_end + pd.Timedelta(days=days_after)
        after_sales = self.sales_df[
            (self.sales_df['transaction_date'] > promo_end) &
            (self.sales_df['transaction_date'] <= after_end)
        ]
        
        # Calculate metrics
        before_revenue = before_sales['total_amount'].sum()
        during_revenue = during_sales['total_amount'].sum()
        after_revenue = after_sales['total_amount'].sum()
        
        before_transactions = len(before_sales)
        during_transactions = len(during_sales)
        after_transactions = len(after_sales)
        
        # Calculate lift
        baseline_revenue = before_revenue / days_before if days_before > 0 else 0
        during_daily_revenue = during_revenue / ((promo_end - promo_start).days + 1) if (promo_end - promo_start).days >= 0 else during_revenue
        
        revenue_lift = ((during_daily_revenue - baseline_revenue) / baseline_revenue * 100) if baseline_revenue > 0 else 0
        
        # Convert numpy types to native Python types for JSON serialization
        return {
            'promotion_id': int(promotion_id) if promotion_id else 'All',
            'before_period': {
                'revenue': float(round(before_revenue, 2)),
                'transactions': int(before_transactions),
                'avg_daily_revenue': float(round(before_revenue / days_before, 2) if days_before > 0 else 0)
            },
            'during_promotion': {
                'revenue': float(round(during_revenue, 2)),
                'transactions': int(during_transactions),
                'avg_daily_revenue': float(round(during_daily_revenue, 2))
            },
            'after_period': {
                'revenue': float(round(after_revenue, 2)),
                'transactions': int(after_transactions),
                'avg_daily_revenue': float(round(after_revenue / days_after, 2) if days_after > 0 else 0)
            },
            'revenue_lift_percent': float(round(revenue_lift, 2))
        }
    
    def category_basket_analysis(self) -> pd.DataFrame:
        """Analyze basket composition by category"""
        # Get unique categories per transaction
        transaction_categories = self.sales_df.groupby('transaction_id')['category'].apply(
            lambda x: list(set(x))
        )
        
        # Count category combinations
        category_counts = Counter()
        for categories in transaction_categories:
            if len(categories) > 1:
                # Count pairs
                for pair in combinations(categories, 2):
                    category_counts[pair] += 1
        
        # Convert to DataFrame
        if category_counts:
            result = pd.DataFrame([
                {
                    'category_1': pair[0],
                    'category_2': pair[1],
                    'frequency': count
                }
                for pair, count in category_counts.most_common(10)
            ])
        else:
            result = pd.DataFrame(columns=['category_1', 'category_2', 'frequency'])
        
        return result

