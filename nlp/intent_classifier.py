"""
Intent Classification
Classifies user queries into different analytics intents
"""

import re
from typing import Dict, List, Tuple

class IntentClassifier:
    """Classifies user queries into analytics intents"""
    
    def __init__(self):
        # Intent patterns (keyword-based for MVP)
        self.intent_patterns = {
            'top_products': [
                r'top.*product', r'best.*selling', r'most.*sold', r'sold.*most',
                r'highest.*revenue', r'popular.*product', r'products.*sold.*most',
                r'what.*product.*sold', r'which.*product.*sold', r'products.*sold'
            ],
            'bottom_products': [
                r'worst.*product', r'lowest.*selling', r'least.*sold',
                r'poor.*performing', r'bottom.*product'
            ],
            'trend_analysis': [
                r'trend', r'over.*time', r'growth', r'decline',
                r'change.*over', r'performance.*over'
            ],
            'category_analysis': [
                r'category', r'categories', r'by.*category',
                r'category.*performance'
            ],
            'store_performance': [
                r'store', r'stores', r'location', r'underperforming.*store',
                r'best.*store', r'worst.*store'
            ],
            'customer_segmentation': [
                r'customer.*segment', r'high.*value.*customer',
                r'rfm', r'customer.*segment', r'segment.*customer'
            ],
            'churn_risk': [
                r'churn', r'at.*risk', r'customer.*risk',
                r'losing.*customer'
            ],
            'basket_analysis': [
                r'basket', r'frequently.*bought', r'products.*together',
                r'association', r'bundled'
            ],
            'promotion_impact': [
                r'promotion', r'campaign.*impact', r'discount.*effect',
                r'promo.*performance'
            ],
            'inventory_status': [
                r'inventory', r'stock', r'overstock', r'understock',
                r'slow.*moving', r'reorder'
            ],
            'marketing_roi': [
                r'marketing.*roi', r'campaign.*roi', r'channel.*performance',
                r'marketing.*effectiveness'
            ],
            'executive_summary': [
                r'summary', r'overview', r'executive', r'weekly.*summary',
                r'monthly.*summary', r'highlights'
            ],
            'anomaly_detection': [
                r'anomaly', r'anomalies', r'unusual', r'outlier',
                r'strange', r'unexpected'
            ],
            'growth_analysis': [
                r'growth', r'grew', r'increase', r'decline',
                r'decrease', r'change'
            ]
        }
    
    def classify(self, query: str) -> Tuple[str, float]:
        """Classify query intent and return (intent, confidence)"""
        query_lower = query.lower()
        
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    score += 1
            
            if score > 0:
                intent_scores[intent] = score
        
        if not intent_scores:
            return ('general_query', 0.5)
        
        # Get intent with highest score
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = min(intent_scores[best_intent] / 3.0, 1.0)  # Normalize to 0-1
        
        return (best_intent, confidence)
    
    def get_multiple_intents(self, query: str, top_n: int = 3) -> List[Tuple[str, float]]:
        """Get top N intents for a query"""
        query_lower = query.lower()
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    score += 1
            
            if score > 0:
                intent_scores[intent] = score / 3.0  # Normalize
        
        if not intent_scores:
            return [('general_query', 0.5)]
        
        # Sort by score and return top N
        sorted_intents = sorted(intent_scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_intents[:top_n]

