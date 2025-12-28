"""
API Models
Pydantic models for request/response validation
"""

from pydantic import BaseModel
from typing import Dict, List, Optional, Any

class ChatRequest(BaseModel):
    """Chat request model"""
    query: str
    session_id: str = "default"
    include_chart: bool = True

class ChatResponse(BaseModel):
    """Chat response model"""
    success: bool
    query: str
    intent: str
    confidence: float
    response_text: str
    data: Optional[Dict[str, Any]] = None
    chart_html: Optional[str] = None
    chart_json: Optional[str] = None
    entities: Optional[Dict] = None
    error: Optional[str] = None

class AnalyticsRequest(BaseModel):
    """Analytics request model"""
    analytics_type: str
    parameters: Optional[Dict[str, Any]] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str

