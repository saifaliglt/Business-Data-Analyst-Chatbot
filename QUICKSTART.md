# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Generate Sample Data
```bash
python data/generate_sample_data.py
```

### Step 3: Start Backend (Terminal 1)
```bash
uvicorn api.main:app --reload --port 8000
```

### Step 4: Start Frontend (Terminal 2)
```bash
streamlit run frontend/app.py
```

### Step 5: Open Browser
Navigate to http://localhost:8501

## 📝 Try These Queries

1. **Sales Analysis**
   - "What products sold the most last weekend?"
   - "Show me top 10 products by revenue"
   - "Which categories declined last month?"

2. **Customer Insights**
   - "Show me high-value customers"
   - "Which customer segment grew fastest?"
   - "Who is at risk of churning?"

3. **Store Performance**
   - "Show underperforming stores"
   - "Which stores performed best?"
   - "Compare store performance by region"

4. **Inventory**
   - "Show me inventory health"
   - "What items are overstocked?"
   - "Which products need reordering?"

5. **Marketing**
   - "Which promotions had the best ROI?"
   - "Compare marketing channels"
   - "Show me campaign performance"

6. **Executive Summary**
   - "Give me a weekly summary"
   - "Any anomalies today?"
   - "What are the key insights?"

## 🎯 Features to Explore

- **Natural Language Queries**: Ask questions in plain English
- **Automatic Visualizations**: Charts are generated automatically
- **Context Memory**: Ask follow-up questions
- **Multi-Domain Analytics**: Sales, Customer, Inventory, Marketing, Promotions
- **Anomaly Detection**: Automatic flagging of unusual patterns

## 🔧 Troubleshooting

**API Not Connecting?**
- Check if backend is running: http://localhost:8000/health
- Verify port 8000 is not in use

**No Data?**
- Run `python data/generate_sample_data.py` again
- Check `data/sample_data.db` exists

**Import Errors?**
- Ensure you're in the project root directory
- Verify all dependencies: `pip list`

## 📊 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 💡 Tips

- Use the sidebar quick actions for common queries
- Charts are interactive - hover for details
- Data tables are sortable and filterable
- Clear conversation to start fresh

