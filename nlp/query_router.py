"""
Query Router
Routes queries to appropriate analytics modules based on intent classification
"""

from typing import Dict, Any, Optional
from nlp.intent_classifier import IntentClassifier
from nlp.entity_extractor import EntityExtractor
from analytics.sales_analytics import SalesAnalytics
from analytics.customer_analytics import CustomerAnalytics
from analytics.promotion_analytics import PromotionAnalytics
from analytics.inventory_analytics import InventoryAnalytics
from analytics.marketing_analytics import MarketingAnalytics
from utils.data_loader import DataLoader
from datetime import datetime, timedelta

class QueryRouter:
    """Routes user queries to appropriate analytics functions"""
    
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        
        # Initialize analytics modules
        self._init_analytics()
    
    def _init_analytics(self):
        """Initialize all analytics modules with data"""
        sales_df = self.data_loader.load_sales()
        customers_df = self.data_loader.load_customers()
        products_df = self.data_loader.load_products()
        stores_df = self.data_loader.load_stores()
        campaigns_df = self.data_loader.load_campaigns()
        inventory_df = self.data_loader.load_inventory()
        
        self.sales_analytics = SalesAnalytics(sales_df, products_df)
        self.customer_analytics = CustomerAnalytics(customers_df, sales_df)
        self.promotion_analytics = PromotionAnalytics(sales_df)
        self.inventory_analytics = InventoryAnalytics(inventory_df, sales_df)
        self.marketing_analytics = MarketingAnalytics(campaigns_df, sales_df)
    
    def route_query(self, query: str) -> Dict[str, Any]:
        """Route query to appropriate analytics function"""
        # Classify intent
        intent, confidence = self.intent_classifier.classify(query)
        
        # Extract entities
        entities = self.entity_extractor.extract(query)
        
        # Extract date range from entities
        start_date = entities.get('dates', {}).get('start_date')
        end_date = entities.get('dates', {}).get('end_date')
        
        # Fallback: If intent is general but query has product-related keywords, try top_products
        query_lower = query.lower()
        if intent == 'general_query':
            # Check for product-related keywords
            product_keywords = ['product', 'products', 'sold', 'selling']
            ranking_keywords = ['most', 'top', 'best', 'highest']
            if any(kw in query_lower for kw in product_keywords) and any(kw in query_lower for kw in ranking_keywords):
                intent = 'top_products'
                confidence = 0.7
            elif ('frequently' in query_lower or 'together' in query_lower) and 'product' in query_lower:
                intent = 'basket_analysis'
                confidence = 0.7
        
        # Route based on intent
        try:
            if intent == 'top_products':
                result = self._handle_top_products(query, entities, start_date, end_date)
            elif intent == 'bottom_products':
                result = self._handle_bottom_products(query, entities, start_date, end_date)
            elif intent == 'trend_analysis':
                result = self._handle_trend_analysis(query, entities, start_date, end_date)
            elif intent == 'category_analysis':
                result = self._handle_category_analysis(query, entities, start_date, end_date)
            elif intent == 'store_performance':
                result = self._handle_store_performance(query, entities, start_date, end_date)
            elif intent == 'customer_segmentation':
                result = self._handle_customer_segmentation(query, entities)
            elif intent == 'churn_risk':
                result = self._handle_churn_risk(query, entities)
            elif intent == 'basket_analysis':
                result = self._handle_basket_analysis(query, entities)
            elif intent == 'promotion_impact':
                result = self._handle_promotion_impact(query, entities)
            elif intent == 'inventory_status':
                result = self._handle_inventory_status(query, entities)
            elif intent == 'marketing_roi':
                result = self._handle_marketing_roi(query, entities)
            elif intent == 'executive_summary':
                result = self._handle_executive_summary(query, entities, start_date, end_date)
            elif intent == 'anomaly_detection':
                result = self._handle_anomaly_detection(query, entities, start_date, end_date)
            elif intent == 'growth_analysis':
                result = self._handle_growth_analysis(query, entities, start_date, end_date)
            else:
                result = self._handle_general_query(query, entities)
            
            return {
                'success': True,
                'intent': intent,
                'confidence': confidence,
                'entities': entities,
                'result': result
            }
        except Exception as e:
            return {
                'success': False,
                'intent': intent,
                'error': str(e),
                'message': f"Error processing query: {str(e)}"
            }
    
    def _handle_top_products(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle top products queries"""
        n = 10
        if entities.get('numbers'):
            n = min(entities['numbers'][0], 50)  # Cap at 50
        
        by = 'revenue'
        if 'quantity' in query.lower():
            by = 'quantity'
        
        top_products = self.sales_analytics.top_products(n=n, by=by, start_date=start_date, end_date=end_date)
        
        return {
            'type': 'top_products',
            'data': top_products.to_dict('records'),
            'summary': f"Top {len(top_products)} products by {by}"
        }
    
    def _handle_bottom_products(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle bottom products queries"""
        n = 10
        if entities.get('numbers'):
            n = min(entities['numbers'][0], 50)
        
        by = 'revenue'
        if 'quantity' in query.lower():
            by = 'quantity'
        
        bottom_products = self.sales_analytics.bottom_products(n=n, by=by, start_date=start_date, end_date=end_date)
        
        return {
            'type': 'bottom_products',
            'data': bottom_products.to_dict('records'),
            'summary': f"Bottom {len(bottom_products)} products by {by}"
        }
    
    def _handle_trend_analysis(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle trend analysis queries"""
        period = 'daily'
        if entities.get('time_periods'):
            if 'weekly' in entities['time_periods']:
                period = 'weekly'
            elif 'monthly' in entities['time_periods']:
                period = 'monthly'
        
        trend_data = self.sales_analytics.trend_analysis(period=period, start_date=start_date, end_date=end_date)
        
        return {
            'type': 'trend_analysis',
            'data': trend_data.to_dict('records'),
            'period': period,
            'summary': f"Sales trend analysis ({period})"
        }
    
    def _handle_category_analysis(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle category analysis queries"""
        category_perf = self.sales_analytics.category_performance(start_date=start_date, end_date=end_date)
        
        return {
            'type': 'category_analysis',
            'data': category_perf.to_dict('records'),
            'summary': "Category performance analysis"
        }
    
    def _handle_store_performance(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle store performance queries"""
        if 'underperforming' in query.lower():
            stores = self.sales_analytics.underperforming_stores(start_date=start_date, end_date=end_date)
            return {
                'type': 'underperforming_stores',
                'data': stores.to_dict('records'),
                'summary': "Underperforming stores identified"
            }
        else:
            stores = self.sales_analytics.store_performance(start_date=start_date, end_date=end_date)
            return {
                'type': 'store_performance',
                'data': stores.to_dict('records'),
                'summary': "Store performance analysis"
            }
    
    def _handle_customer_segmentation(self, query: str, entities: Dict) -> Dict:
        """Handle customer segmentation queries"""
        if 'high value' in query.lower() or 'high-value' in query.lower():
            customers = self.customer_analytics.high_value_customers(n=20)
            return {
                'type': 'high_value_customers',
                'data': customers.to_dict('records'),
                'summary': "High-value customers identified"
            }
        else:
            rfm = self.customer_analytics.rfm_segmentation()
            return {
                'type': 'rfm_segmentation',
                'data': rfm.to_dict('records'),
                'summary': "RFM customer segmentation"
            }
    
    def _handle_churn_risk(self, query: str, entities: Dict) -> Dict:
        """Handle churn risk queries"""
        churn_risk = self.customer_analytics.churn_risk_scoring()
        high_risk = churn_risk[churn_risk['risk_level'] == 'High'].head(20)
        
        return {
            'type': 'churn_risk',
            'data': high_risk.to_dict('records'),
            'summary': "High churn risk customers identified"
        }
    
    def _handle_basket_analysis(self, query: str, entities: Dict) -> Dict:
        """Handle basket analysis queries"""
        if 'together' in query.lower() or 'frequently' in query.lower():
            products_together = self.promotion_analytics.products_bought_together()
            return {
                'type': 'products_together',
                'data': products_together,
                'summary': "Products frequently bought together"
            }
        else:
            basket_stats = self.promotion_analytics.basket_analysis()
            return {
                'type': 'basket_stats',
                'data': basket_stats,
                'summary': "Basket size and value analysis"
            }
    
    def _handle_promotion_impact(self, query: str, entities: Dict) -> Dict:
        """Handle promotion impact queries"""
        promotion_id = None
        if entities.get('numbers'):
            promotion_id = entities['numbers'][0]
        
        impact = self.promotion_analytics.promotion_impact(promotion_id=promotion_id)
        return {
            'type': 'promotion_impact',
            'data': impact,
            'summary': "Promotion impact analysis"
        }
    
    def _handle_inventory_status(self, query: str, entities: Dict) -> Dict:
        """Handle inventory status queries"""
        if 'overstock' in query.lower():
            items = self.inventory_analytics.overstock_items()
            return {
                'type': 'overstock',
                'data': items.to_dict('records'),
                'summary': "Overstocked items identified"
            }
        elif 'understock' in query.lower():
            items = self.inventory_analytics.understock_items()
            return {
                'type': 'understock',
                'data': items.to_dict('records'),
                'summary': "Understocked items identified"
            }
        elif 'slow' in query.lower():
            items = self.inventory_analytics.slow_moving_items()
            return {
                'type': 'slow_moving',
                'data': items.to_dict('records'),
                'summary': "Slow-moving items identified"
            }
        else:
            health = self.inventory_analytics.inventory_health_summary()
            return {
                'type': 'inventory_health',
                'data': health,
                'summary': "Overall inventory health"
            }
    
    def _handle_marketing_roi(self, query: str, entities: Dict) -> Dict:
        """Handle marketing ROI queries"""
        roi = self.marketing_analytics.campaign_roi()
        channel_comparison = self.marketing_analytics.channel_comparison()
        
        return {
            'type': 'marketing_roi',
            'data': {
                'campaigns': roi.to_dict('records'),
                'channels': channel_comparison.to_dict('records')
            },
            'summary': "Marketing ROI and channel performance"
        }
    
    def _handle_executive_summary(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle executive summary queries"""
        # Get key metrics
        top_products = self.sales_analytics.top_products(n=5, start_date=start_date, end_date=end_date)
        growth = self.sales_analytics.growth_analysis()
        store_perf = self.sales_analytics.store_performance(start_date=start_date, end_date=end_date)
        inventory_health = self.inventory_analytics.inventory_health_summary()
        marketing_eff = self.marketing_analytics.marketing_efficiency()
        
        # Detect anomalies
        anomalies = []
        if growth.get('significant_decline_periods'):
            anomalies.append(f"Sales decline detected: {len(growth['significant_decline_periods'])} periods")
        if inventory_health.get('understock_count', 0) > 10:
            anomalies.append(f"High understock count: {inventory_health['understock_count']} items")
        
        return {
            'type': 'executive_summary',
            'data': {
                'top_products': top_products.to_dict('records'),
                'growth_analysis': growth,
                'store_performance': store_perf.head(5).to_dict('records'),
                'inventory_health': inventory_health,
                'marketing_efficiency': marketing_eff,
                'anomalies': anomalies
            },
            'summary': "Executive summary with key metrics and anomalies"
        }
    
    def _handle_anomaly_detection(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle anomaly detection queries"""
        growth = self.sales_analytics.growth_analysis()
        anomalies = []
        
        if growth.get('significant_decline_periods'):
            for period in growth['significant_decline_periods']:
                anomalies.append({
                    'type': 'sales_decline',
                    'date': period.get('date'),
                    'revenue': period.get('revenue'),
                    'decline_percent': abs(period.get('revenue_growth', 0))
                })
        
        inventory_health = self.inventory_analytics.inventory_health_summary()
        if inventory_health.get('understock_count', 0) > 10:
            anomalies.append({
                'type': 'inventory_understock',
                'count': inventory_health['understock_count'],
                'severity': 'high' if inventory_health['understock_count'] > 20 else 'medium'
            })
        
        return {
            'type': 'anomalies',
            'data': anomalies,
            'summary': f"Found {len(anomalies)} anomalies"
        }
    
    def _handle_growth_analysis(self, query: str, entities: Dict, start_date: Optional[str], end_date: Optional[str]) -> Dict:
        """Handle growth analysis queries"""
        period = 'weekly'
        if entities.get('time_periods'):
            if 'monthly' in entities['time_periods']:
                period = 'monthly'
        
        growth = self.sales_analytics.growth_analysis(period=period)
        
        # Check for segment growth if mentioned
        if 'segment' in query.lower():
            segment = None
            if 'high value' in query.lower():
                segment = 'High Value'
            elif 'new' in query.lower():
                segment = 'New'
            
            if segment:
                segment_growth = self.customer_analytics.segment_growth(segment=segment)
                growth['segment_growth'] = segment_growth
        
        return {
            'type': 'growth_analysis',
            'data': growth,
            'summary': f"Growth analysis ({period})"
        }
    
    def _handle_general_query(self, query: str, entities: Dict) -> Dict:
        """Handle general/unclassified queries"""
        return {
            'type': 'general',
            'data': {},
            'summary': "I understand you're asking about business analytics. Could you be more specific? For example:\n- 'What products sold the most last weekend?'\n- 'Show me high-value customers'\n- 'Which stores are underperforming?'"
        }

