"""
FastAPI Main Application
Backend API for Business & Data Analyst Chatbot
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from api.models import ChatRequest, ChatResponse, AnalyticsRequest, HealthResponse
from nlp.query_router import QueryRouter
from visualization.chart_generator import ChartGenerator
from utils.data_loader import DataLoader
from utils.context_memory import get_context
import traceback

# Initialize components (global state)
data_loader = None
query_router = None
chart_generator = ChartGenerator()

def initialize_app():
    """Initialize application components"""
    global data_loader, query_router
    try:
        data_loader = DataLoader()
        query_router = QueryRouter(data_loader)
        print("[OK] Application initialized successfully")
    except FileNotFoundError as e:
        print(f"[WARNING] {e}")
        print("[WARNING] Server will start but queries may fail until data is generated.")
        print("[WARNING] Run: python data/generate_sample_data.py")
        # Don't raise - allow server to start even without data
        data_loader = None
        query_router = None
    except Exception as e:
        print(f"[ERROR] Error initializing application: {e}")
        traceback.print_exc()
        # Don't raise - allow server to start but mark as uninitialized
        data_loader = None
        query_router = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown"""
    # Startup
    initialize_app()
    yield
    # Shutdown (cleanup if needed)
    global data_loader
    if data_loader:
        try:
            data_loader.close()
        except:
            pass

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="Business & Data Analyst Chatbot API",
    description="API for natural language business analytics queries",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check"""
    return {
        "status": "healthy",
        "message": "Business & Data Analyst Chatbot API is running"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Verify data loader is working
        if data_loader is None:
            return {"status": "error", "message": "Data loader not initialized"}
        
        # Try loading a small dataset
        test_data = data_loader.load_products()
        return {
            "status": "healthy",
            "message": f"API is operational. Loaded {len(test_data)} products."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Health check failed: {str(e)}"
        }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - processes natural language queries
    """
    try:
        if query_router is None:
            return ChatResponse(
                success=False,
                query=request.query,
                intent='error',
                confidence=0.0,
                response_text="[WARNING] Server is not fully initialized. Please ensure the database exists. Run: python data/generate_sample_data.py",
                error="Query router not initialized. Database may be missing."
            )
        
        # Get conversation context
        context = get_context(request.session_id)
        
        # Route query
        result = query_router.route_query(request.query)
        
        if not result.get('success'):
            return ChatResponse(
                success=False,
                query=request.query,
                intent=result.get('intent', 'unknown'),
                confidence=0.0,
                response_text=result.get('message', 'Error processing query'),
                error=result.get('error')
            )
        
        # Generate response text
        try:
            response_text = _generate_response_text(result)
        except Exception as text_error:
            # Fallback to simple response if generation fails
            print(f"Warning: Response text generation failed: {text_error}")
            response_text = result.get('result', {}).get('summary', 'Analysis complete')
        
        # Add to conversation context
        context.add_exchange(
            query=request.query,
            response=response_text,
            intent=result.get('intent'),
            entities=result.get('entities')
        )
        
        # Generate chart if requested
        chart_html = None
        chart_json = None
        if request.include_chart and result.get('result'):
            try:
                chart_fig = chart_generator.chart_for_result(result['result'])
                if chart_fig:
                    chart_html = chart_generator.chart_to_html(chart_fig)
                    chart_json = chart_generator.chart_to_json(chart_fig)
            except Exception as chart_error:
                # Chart generation failed, but don't fail the entire request
                print(f"Warning: Chart generation failed: {chart_error}")
                chart_html = None
                chart_json = None
        
        return ChatResponse(
            success=True,
            query=request.query,
            intent=result.get('intent'),
            confidence=result.get('confidence', 0.0),
            response_text=response_text,
            data=result.get('result'),
            chart_html=chart_html,
            chart_json=chart_json,
            entities=result.get('entities')
        )
    
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        return ChatResponse(
            success=False,
            query=request.query,
            intent='error',
            confidence=0.0,
            response_text=f"Error processing your query: {error_msg}",
            error=error_msg
        )

def _generate_response_text(result: dict) -> str:
    """Generate human-readable response text from result"""
    result_data = result.get('result', {})
    result_type = result_data.get('type', 'general')
    summary = result_data.get('summary', 'Analysis complete')
    data = result_data.get('data', {})
    
    response_parts = [summary]
    
    # Add specific insights based on result type
    if result_type == 'top_products':
        if isinstance(data, list) and len(data) > 0:
            top_product = data[0]
            response_parts.append(f"\n🏆 Top product: {top_product.get('product_name')} with revenue of ${top_product.get('total_revenue', 0):,.2f}")
    
    elif result_type == 'trend_analysis':
        if isinstance(data, list) and len(data) > 1:
            recent = data[-1]
            previous = data[-2] if len(data) > 1 else None
            if previous and previous.get('revenue', 0) != 0:
                prev_revenue = previous.get('revenue', 0)
                change = ((recent.get('revenue', 0) - prev_revenue) / prev_revenue) * 100
                trend = "📈 increasing" if change > 0 else "📉 decreasing"
                response_parts.append(f"\n{trend} by {abs(change):.1f}% compared to previous period")
    
    elif result_type == 'store_performance':
        if isinstance(data, list) and len(data) > 0:
            best_store = data[0]
            response_parts.append(f"\n🏪 Best performing store: {best_store.get('store')} with ${best_store.get('total_revenue', 0):,.2f} revenue")
    
    elif result_type == 'high_value_customers':
        if isinstance(data, list):
            response_parts.append(f"\n👥 Identified {len(data)} high-value customers")
            if len(data) > 0:
                top_customer = data[0]
                response_parts.append(f"Top customer ID: {top_customer.get('customer_id')} with value of ${top_customer.get('monetary_value', 0):,.2f}")
    
    elif result_type == 'executive_summary':
        if isinstance(data, dict):
            anomalies = data.get('anomalies', [])
            if anomalies:
                response_parts.append(f"\n⚠️ Anomalies detected: {len(anomalies)}")
                for anomaly in anomalies[:3]:
                    response_parts.append(f"  • {anomaly}")
            else:
                response_parts.append("\n✅ No significant anomalies detected")
    
    elif result_type == 'inventory_health':
        if isinstance(data, dict):
            response_parts.append(f"\n📦 Inventory Status:")
            response_parts.append(f"  • Overstock: {data.get('overstock_count', 0)} items")
            response_parts.append(f"  • Understock: {data.get('understock_count', 0)} items")
            response_parts.append(f"  • Slow moving: {data.get('slow_moving_count', 0)} items")
    
    elif result_type == 'marketing_roi':
        if isinstance(data, dict) and 'channels' in data:
            channels = data['channels']
            if isinstance(channels, list) and len(channels) > 0:
                best_channel = channels[0]
                response_parts.append(f"\n📢 Best performing channel: {best_channel.get('channel')} with {best_channel.get('roi', 0):.1f}% ROI")
    
    elif result_type == 'products_together':
        if isinstance(data, list) and len(data) > 0:
            top_pair = data[0]
            response_parts.append(f"\n🛒 Most frequently bought together: {top_pair.get('product_1')} + {top_pair.get('product_2')} ({top_pair.get('frequency')} times)")
    
    # Add data summary if available
    if isinstance(data, list) and len(data) > 0:
        response_parts.append(f"\n📊 Showing {min(len(data), 10)} results")
    elif isinstance(data, dict) and data:
        response_parts.append("\n📊 Analysis complete with detailed metrics")
    
    return "\n".join(response_parts)

@app.get("/analytics/types")
async def get_analytics_types():
    """Get list of available analytics types"""
    return {
        "analytics_types": [
            "top_products",
            "bottom_products",
            "trend_analysis",
            "category_analysis",
            "store_performance",
            "customer_segmentation",
            "churn_risk",
            "basket_analysis",
            "promotion_impact",
            "inventory_status",
            "marketing_roi",
            "executive_summary",
            "anomaly_detection",
            "growth_analysis"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

