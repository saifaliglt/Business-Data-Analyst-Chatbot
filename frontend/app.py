"""
Streamlit Frontend
Chat interface for Business & Data Analyst Chatbot
"""

import streamlit as st
import requests
import json
import plotly.graph_objects as go
from typing import Dict, Any

# Page configuration
st.set_page_config(
    page_title="Business & Data Analyst Chatbot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API endpoint
API_URL = "http://localhost:8000"

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'session_id' not in st.session_state:
    st.session_state.session_id = "default"
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

def check_api_health():
    """Check if API is available"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def send_chat_message(query: str, include_chart: bool = True) -> Dict[str, Any]:
    """Send chat message to API"""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "query": query,
                "session_id": st.session_state.session_id,
                "include_chart": include_chart
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError as e:
        return {
            "success": False,
            "response_text": f"""**❌ Backend Server Not Running**

The FastAPI backend server is not running on {API_URL}.

**To fix this:**

1. **Open a new terminal/command prompt**
2. **Navigate to the project directory:**
   ```
   cd "C:\\Upwork\\MVP for Proposal"
   ```
3. **Start the backend server:**
   ```
   python -m uvicorn api.main:app --reload --port 8000
   ```
   
   Or use the batch file:
   ```
   start_backend.bat
   ```

4. **Wait for the message:** `[OK] Application initialized successfully`
5. **Then try your query again**

**Alternative:** Check if the server is running on a different port or if there's a firewall blocking the connection.""",
            "error": str(e)
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "response_text": f"Error connecting to API: {str(e)}. Make sure the FastAPI server is running on {API_URL}",
            "error": str(e)
        }

def display_chart(chart_json: str):
    """Display Plotly chart from JSON"""
    if chart_json:
        try:
            chart_data = json.loads(chart_json)
            fig = go.Figure(chart_data)
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error displaying chart: {e}")

# Main UI
st.title("📊 Business & Data Analyst Chatbot")
st.markdown("Ask questions about your business data in natural language!")

# Sidebar
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This chatbot helps you analyze:
    - **Sales & Products**: Top products, trends, growth
    - **Customers**: Segmentation, churn risk, high-value
    - **Promotions**: Impact analysis, basket analysis
    - **Inventory**: Stock levels, overstock/understock
    - **Marketing**: ROI, channel performance
    
    **Example Queries:**
    - "What products sold the most last weekend?"
    - "Show me high-value customers"
    - "Which stores are underperforming?"
    - "Give me a weekly summary"
    """)
    
    st.header("🔧 Settings")
    api_status = check_api_health()
    if api_status:
        st.success("✅ API Connected")
        try:
            health_response = requests.get(f"{API_URL}/health", timeout=2)
            if health_response.status_code == 200:
                health_data = health_response.json()
                st.info(f"Status: {health_data.get('message', 'OK')}")
        except:
            pass
    else:
        st.error("❌ API Not Available")
        st.warning("**Backend server is not running!**")
        st.markdown("""
        **To start the backend:**
        
        1. Open a **new terminal/command prompt**
        2. Run:
        ```bash
        python -m uvicorn api.main:app --reload --port 8000
        ```
        
        3. Or double-click: `start_backend.bat`
        
        4. Wait for: `[OK] Application initialized successfully`
        
        5. Refresh this page
        """)
    
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.rerun()
    
    st.header("📈 Quick Actions")
    quick_queries = [
        "What products sold the most last weekend?",
        "Show me high-value customers",
        "Which stores are underperforming?",
        "Give me a weekly summary",
        "Any anomalies today?",
        "What products are frequently bought together?",
        "Show me inventory health"
    ]
    
    for q in quick_queries:
        if st.button(q, key=f"quick_{q}", use_container_width=True):
            st.session_state.pending_query = q

# Main chat interface
chat_container = st.container()

# Display chat history
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Display chart if available
            if "chart_json" in message and message["chart_json"]:
                display_chart(message["chart_json"])
            
            # Display data table if available
            if "data" in message and message["data"]:
                data = message["data"]
                if isinstance(data, dict) and "data" in data:
                    data_list = data["data"]
                    if isinstance(data_list, list) and len(data_list) > 0:
                        try:
                            import pandas as pd
                            df = pd.DataFrame(data_list)
                            st.dataframe(df, use_container_width=True, hide_index=True)
                        except:
                            pass

# Handle pending query from quick actions
if 'pending_query' in st.session_state:
    query = st.session_state.pending_query
    del st.session_state.pending_query
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": query})
    
    # Get response
    with st.spinner("Analyzing..."):
        response = send_chat_message(query)
    
    # Add assistant response
    response_text = response.get("response_text", "No response")
    chart_json = response.get("chart_json")
    data = response.get("data")
    
    assistant_message = {
        "role": "assistant",
        "content": response_text
    }
    
    if chart_json:
        assistant_message["chart_json"] = chart_json
    if data:
        assistant_message["data"] = data
    
    st.session_state.messages.append(assistant_message)
    st.rerun()

# Chat input
if prompt := st.chat_input("Ask a question about your business data..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Get response
    with st.spinner("Analyzing your query..."):
        response = send_chat_message(prompt)
    
    # Add assistant response
    response_text = response.get("response_text", "I'm sorry, I couldn't process your query.")
    chart_json = response.get("chart_json")
    data = response.get("data")
    
    assistant_message = {
        "role": "assistant",
        "content": response_text
    }
    
    if chart_json:
        assistant_message["chart_json"] = chart_json
    if data:
        assistant_message["data"] = data
    
    st.session_state.messages.append(assistant_message)
    st.rerun()

# Display current message in chat
if st.session_state.messages:
    last_message = st.session_state.messages[-1]
    with st.chat_message(last_message["role"]):
        st.markdown(last_message["content"])
        
        if "chart_json" in last_message:
            display_chart(last_message["chart_json"])
        
        if "data" in last_message and last_message["data"]:
            data = last_message["data"]
            if isinstance(data, dict) and "data" in data:
                data_list = data["data"]
                if isinstance(data_list, list) and len(data_list) > 0:
                    try:
                        import pandas as pd
                        df = pd.DataFrame(data_list)
                        st.dataframe(df, use_container_width=True, hide_index=True)
                    except:
                        pass

# Footer
st.markdown("---")
st.markdown("**Business & Data Analyst Chatbot MVP** | Built with FastAPI, Streamlit, and Plotly")

