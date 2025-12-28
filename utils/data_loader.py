"""
Data Loading Utilities
Handles loading data from SQLite database or CSV files.
"""

import pandas as pd
import sqlite3
import os
from typing import Optional

class DataLoader:
    """Loads data from database or CSV files"""
    
    def __init__(self, db_path: str = 'data/sample_data.db'):
        self.db_path = db_path
        self._conn = None
    
    def _get_connection(self):
        """Get database connection"""
        if self._conn is None:
            if os.path.exists(self.db_path):
                self._conn = sqlite3.connect(self.db_path)
            else:
                raise FileNotFoundError(f"Database not found at {self.db_path}. Please run data/generate_sample_data.py first.")
        return self._conn
    
    def load_sales(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
        """Load sales data"""
        conn = self._get_connection()
        query = "SELECT * FROM sales"
        
        if start_date or end_date:
            conditions = []
            if start_date:
                conditions.append(f"transaction_date >= '{start_date}'")
            if end_date:
                conditions.append(f"transaction_date <= '{end_date}'")
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        df = pd.read_sql_query(query, conn)
        df['transaction_date'] = pd.to_datetime(df['transaction_date'])
        return df
    
    def load_customers(self) -> pd.DataFrame:
        """Load customer data"""
        conn = self._get_connection()
        return pd.read_sql_query("SELECT * FROM customers", conn)
    
    def load_products(self) -> pd.DataFrame:
        """Load product data"""
        conn = self._get_connection()
        return pd.read_sql_query("SELECT * FROM products", conn)
    
    def load_stores(self) -> pd.DataFrame:
        """Load store data"""
        conn = self._get_connection()
        return pd.read_sql_query("SELECT * FROM stores", conn)
    
    def load_campaigns(self) -> pd.DataFrame:
        """Load campaign data"""
        conn = self._get_connection()
        df = pd.read_sql_query("SELECT * FROM campaigns", conn)
        df['start_date'] = pd.to_datetime(df['start_date'])
        df['end_date'] = pd.to_datetime(df['end_date'])
        return df
    
    def load_inventory(self) -> pd.DataFrame:
        """Load inventory data"""
        conn = self._get_connection()
        return pd.read_sql_query("SELECT * FROM inventory", conn)
    
    def close(self):
        """Close database connection"""
        if self._conn:
            self._conn.close()
            self._conn = None

