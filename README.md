# Business & Data Analyst Chatbot MVP

A proof-of-concept chatbot that enables business users to ask natural language questions and receive actionable insights, predictive analytics, visualizations, and executive summaries.

## Features

### Core Capabilities
- **Natural Language Querying**: Ask questions in plain English
- **Multi-Domain Analytics**: Sales, Customer, Inventory, Promotions, Marketing
- **Visualizations**: Automatic chart generation (line, bar, heatmap, funnel)
- **Executive Summaries**: Auto-generated business insights
- **Context Memory**: Follow-up questions with conversation context
- **Anomaly Detection**: Automatic flagging of unusual patterns

### Analytics Modules

1. **Sales & Product Performance**
   - Top/bottom products
   - Trend analysis (daily/weekly)
   - Growth & decline detection
   - Seasonal comparisons

2. **Customer Behavior**
   - RFM segmentation
   - High-value customer detection
   - New vs returning comparison
   - Churn risk scoring

3. **Promotion & Basket Analysis**
   - Products frequently bought together
   - Basket size & value comparison
   - Promotion impact analysis

4. **Inventory Signals**
   - Overstock/understock flags
   - Slow-moving SKUs
   - Demand forecasting

5. **Marketing Effectiveness**
   - Campaign ROI
   - Channel comparison
   - Conversion funnel

## Architecture

```
├── data/
│   ├── generate_sample_data.py    # Sample data generation
│   └── sample_data.db              # SQLite database (generated)
├── analytics/
│   ├── __init__.py
│   ├── sales_analytics.py          # Sales & product analytics
│   ├── customer_analytics.py       # Customer behavior & RFM
│   ├── promotion_analytics.py      # Promotion & basket analysis
│   ├── inventory_analytics.py      # Inventory signals
│   └── marketing_analytics.py     # Marketing effectiveness
├── nlp/
│   ├── __init__.py
│   ├── intent_classifier.py        # Intent classification
│   ├── entity_extractor.py         # Entity extraction
│   └── query_router.py             # Query routing logic
├── visualization/
│   ├── __init__.py
│   └── chart_generator.py          # Chart generation
├── api/
│   ├── __init__.py
│   ├── main.py                     # FastAPI backend
│   └── models.py                   # API models
├── frontend/
│   └── app.py                      # Streamlit UI
├── utils/
│   ├── __init__.py
│   ├── context_memory.py           # Conversation context
│   └── data_loader.py              # Data loading utilities
├── requirements.txt
└── README.md
```

## Setup & Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step-by-Step Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Generate sample data**:
```bash
python data/generate_sample_data.py
```
This will create:
- `data/sample_data.db` - SQLite database with all sample data
- CSV files in `data/` directory for easy inspection

3. **Start the FastAPI backend** (Terminal 1):
```bash
uvicorn api.main:app --reload --port 8000
```
The API will be available at http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

4. **Start the Streamlit frontend** (Terminal 2):
```bash
streamlit run frontend/app.py
```
The frontend will open automatically in your browser at http://localhost:8501

### Quick Start (Windows)
```powershell
# Terminal 1 - Backend
python -m uvicorn api.main:app --reload --port 8000

# Terminal 2 - Frontend  
streamlit run frontend/app.py
```

### Quick Start (Linux/Mac)
```bash
# Terminal 1 - Backend
uvicorn api.main:app --reload --port 8000

# Terminal 2 - Frontend
streamlit run frontend/app.py
```

## Example Queries

- "What products sold the most last weekend?"
- "Which customer segment grew fastest after Ramadan?"
- "Which categories declined last month?"
- "Show underperforming stores"
- "Give me a weekly summary"
- "Any anomalies today?"
- "What products are frequently bought together?"
- "Show me high-value customers"
- "Which promotions had the best ROI?"

## Technology Stack

- **Backend**: FastAPI, Python
- **Frontend**: Streamlit
- **Analytics**: Pandas, NumPy, scikit-learn
- **Visualization**: Matplotlib, Plotly
- **NLP**: LangChain (simple routing)
- **Database**: SQLite (for MVP)

## How It Works

### Query Processing Flow

1. **User Input**: Natural language query entered in Streamlit UI
2. **Intent Classification**: Query is analyzed to determine intent (e.g., "top_products", "trend_analysis")
3. **Entity Extraction**: Extracts entities like dates, products, stores, categories
4. **Query Routing**: Routes to appropriate analytics module based on intent
5. **Analytics Execution**: Runs the relevant analytics function with extracted parameters
6. **Visualization**: Automatically generates appropriate charts (line, bar, pie, etc.)
7. **Response Generation**: Creates human-readable summary with insights
8. **Context Memory**: Stores conversation context for follow-up questions

### Example Flow

**Query**: "What products sold the most last weekend?"

1. Intent: `top_products`
2. Entities: `dates: {start_date: '2024-12-21', end_date: '2024-12-23'}`
3. Route: `SalesAnalytics.top_products(n=10, start_date=..., end_date=...)`
4. Result: DataFrame with top products by revenue
5. Chart: Horizontal bar chart showing top 10 products
6. Response: "Top 10 products by revenue. 🏆 Top product: Laptop with revenue of $15,234.56"

## MVP Scope

This is a proof-of-concept demonstrating:
- End-to-end query flow from natural language to insights
- Multi-domain analytics (Sales, Customer, Inventory, Marketing, Promotions)
- Natural language understanding with intent classification
- Automatic visualization generation
- Business-friendly explanations and summaries
- Conversation context and memory
- Anomaly detection and executive summaries

The system uses mock/sample data and simplified models suitable for enterprise demos. All analytics are based on heuristics and basic statistical methods, making them explainable and suitable for business presentations.

## Troubleshooting

### API Not Connecting
- Ensure FastAPI server is running on port 8000
- Check firewall settings
- Verify no other service is using port 8000

### Database Not Found
- Run `python data/generate_sample_data.py` to create the database
- Ensure you're in the project root directory

### Import Errors
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

### Chart Not Displaying
- Check browser console for JavaScript errors
- Ensure Plotly CDN is accessible (internet connection required)
- Try refreshing the page

