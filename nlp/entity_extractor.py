"""
Entity Extraction
Extracts entities like dates, products, stores, categories from queries
"""

import re
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class EntityExtractor:
    """Extracts entities from user queries"""
    
    def __init__(self):
        # Common product names (will be enhanced with actual product list)
        self.product_keywords = [
            'laptop', 'smartphone', 'tablet', 'headphones', 'camera',
            't-shirt', 'jeans', 'jacket', 'shoes', 'hat',
            'coffee', 'tea', 'snacks', 'beverages', 'desserts',
            'furniture', 'decor', 'tools', 'plants', 'lighting',
            'bicycle', 'yoga mat', 'dumbbells', 'running shoes', 'tennis racket',
            'fiction', 'non-fiction', 'biography', 'cookbook', 'children'
        ]
        
        # Store names
        self.store_keywords = ['store_a', 'store_b', 'store_c', 'store_d', 'store_e']
        
        # Category names
        self.category_keywords = [
            'electronics', 'clothing', 'food', 'beverage', 'home', 'garden',
            'sports', 'books'
        ]
        
        # Time expressions
        self.time_patterns = {
            'today': timedelta(days=0),
            'yesterday': timedelta(days=1),
            'last week': timedelta(days=7),
            'last month': timedelta(days=30),
            'last weekend': timedelta(days=3),  # Approximate
            'last 7 days': timedelta(days=7),
            'last 30 days': timedelta(days=30),
            'last 90 days': timedelta(days=90),
            'this week': timedelta(days=0),
            'this month': timedelta(days=0),
            'after ramadan': timedelta(days=0)  # Placeholder
        }
    
    def extract(self, query: str) -> Dict:
        """Extract all entities from query"""
        query_lower = query.lower()
        
        entities = {
            'products': self._extract_products(query_lower),
            'stores': self._extract_stores(query_lower),
            'categories': self._extract_categories(query_lower),
            'dates': self._extract_dates(query_lower),
            'numbers': self._extract_numbers(query_lower),
            'time_periods': self._extract_time_periods(query_lower)
        }
        
        return entities
    
    def _extract_products(self, query: str) -> List[str]:
        """Extract product names"""
        products = []
        for product in self.product_keywords:
            if product in query:
                products.append(product.title())
        return products
    
    def _extract_stores(self, query: str) -> List[str]:
        """Extract store names"""
        stores = []
        for store in self.store_keywords:
            if store in query:
                stores.append(store.replace('_', '').title())
        return stores
    
    def _extract_categories(self, query: str) -> List[str]:
        """Extract category names"""
        categories = []
        category_mapping = {
            'electronics': 'Electronics',
            'clothing': 'Clothing',
            'food': 'Food & Beverage',
            'beverage': 'Food & Beverage',
            'home': 'Home & Garden',
            'garden': 'Home & Garden',
            'sports': 'Sports',
            'books': 'Books'
        }
        
        for keyword, category in category_mapping.items():
            if keyword in query:
                if category not in categories:
                    categories.append(category)
        
        return categories
    
    def _extract_dates(self, query: str) -> Dict:
        """Extract date ranges"""
        dates = {}
        
        # Check for explicit date patterns
        date_pattern = r'(\d{4})-(\d{2})-(\d{2})'
        matches = re.findall(date_pattern, query)
        if matches:
            dates['explicit_dates'] = matches
        
        # Check for relative dates (check longer patterns first to avoid partial matches)
        # Sort by length (longest first) to match "last weekend" before "last week"
        sorted_patterns = sorted(self.time_patterns.items(), key=lambda x: len(x[0]), reverse=True)
        for time_expr, delta in sorted_patterns:
            if time_expr in query:
                end_date = datetime.now()
                # Special handling for "last weekend" - get previous Saturday and Sunday
                if time_expr == 'last weekend':
                    # Get last Saturday (weekend is Sat-Sun)
                    days_since_saturday = (end_date.weekday() + 2) % 7  # Monday=0, so +2 gives days since Saturday
                    if days_since_saturday == 0:  # Today is Saturday
                        days_since_saturday = 7  # Get previous weekend
                    elif days_since_saturday == 6:  # Today is Sunday
                        days_since_saturday = 1  # Get previous weekend
                    else:
                        days_since_saturday += 7  # Get previous weekend
                    start_date = end_date - timedelta(days=days_since_saturday + 1)  # Saturday
                    end_date = end_date - timedelta(days=days_since_saturday)  # Sunday
                else:
                    start_date = end_date - delta
                dates['start_date'] = start_date.strftime('%Y-%m-%d')
                dates['end_date'] = end_date.strftime('%Y-%m-%d')
                dates['time_expression'] = time_expr
                break
        
        return dates
    
    def _extract_numbers(self, query: str) -> List[int]:
        """Extract numeric values"""
        numbers = re.findall(r'\d+', query)
        return [int(n) for n in numbers]
    
    def _extract_time_periods(self, query: str) -> List[str]:
        """Extract time period indicators"""
        periods = []
        period_keywords = ['daily', 'weekly', 'monthly', 'yearly', 'day', 'week', 'month', 'year']
        
        for period in period_keywords:
            if period in query:
                periods.append(period)
        
        return periods

