"""
Context Memory for Conversation Intelligence
Maintains conversation context for follow-up questions.
"""

from typing import Dict, List, Optional
from datetime import datetime

class ConversationContext:
    """Manages conversation context and memory"""
    
    def __init__(self):
        self.context: Dict[str, any] = {}
        self.conversation_history: List[Dict] = []
        self.max_history = 10  # Keep last 10 exchanges
    
    def add_exchange(self, query: str, response: str, intent: str = None, entities: Dict = None):
        """Add a query-response exchange to history"""
        exchange = {
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'response': response,
            'intent': intent,
            'entities': entities or {}
        }
        self.conversation_history.append(exchange)
        
        # Keep only last N exchanges
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def update_context(self, key: str, value: any):
        """Update context with key-value pair"""
        self.context[key] = value
    
    def get_context(self, key: str, default=None):
        """Get context value by key"""
        return self.context.get(key, default)
    
    def clear_context(self):
        """Clear all context"""
        self.context = {}
    
    def get_recent_entities(self, n: int = 3) -> Dict:
        """Get entities from recent exchanges"""
        recent_entities = {}
        for exchange in self.conversation_history[-n:]:
            if exchange.get('entities'):
                recent_entities.update(exchange['entities'])
        return recent_entities
    
    def get_conversation_summary(self) -> str:
        """Get a summary of recent conversation"""
        if not self.conversation_history:
            return "No previous conversation."
        
        summary = "Recent conversation:\n"
        for exchange in self.conversation_history[-3:]:
            summary += f"- User asked: {exchange['query']}\n"
            if exchange.get('intent'):
                summary += f"  Intent: {exchange['intent']}\n"
        return summary

# Global context manager (in production, use session-based contexts)
_context_manager = {}

def get_context(session_id: str = "default") -> ConversationContext:
    """Get or create context for a session"""
    if session_id not in _context_manager:
        _context_manager[session_id] = ConversationContext()
    return _context_manager[session_id]

