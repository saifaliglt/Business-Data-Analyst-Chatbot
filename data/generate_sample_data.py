"""
Sample Data Generation Script
Creates mock datasets for sales, customers, products, stores, campaigns, and inventory.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3
import os

# Set random seed for reproducibility
np.random.seed(42)

def generate_sales_data(n_transactions=10000, start_date=None, end_date=None):
    """Generate sales transaction data"""
    if start_date is None:
        start_date = datetime.now() - timedelta(days=90)
    if end_date is None:
        end_date = datetime.now()
    
    # Generate date range
    date_range = pd.date_range(start=start_date, end=end_date, freq='H')
    
    transactions = []
    transaction_id = 1000
    
    # Product categories and names
    categories = ['Electronics', 'Clothing', 'Food & Beverage', 'Home & Garden', 'Sports', 'Books']
    products = {
        'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Camera'],
        'Clothing': ['T-Shirt', 'Jeans', 'Jacket', 'Shoes', 'Hat'],
        'Food & Beverage': ['Coffee', 'Tea', 'Snacks', 'Beverages', 'Desserts'],
        'Home & Garden': ['Furniture', 'Decor', 'Tools', 'Plants', 'Lighting'],
        'Sports': ['Bicycle', 'Yoga Mat', 'Dumbbells', 'Running Shoes', 'Tennis Racket'],
        'Books': ['Fiction', 'Non-Fiction', 'Biography', 'Cookbook', 'Children']
    }
    
    # Store locations
    stores = ['Store_A', 'Store_B', 'Store_C', 'Store_D', 'Store_E']
    regions = ['North', 'South', 'East', 'West', 'Central']
    store_regions = dict(zip(stores, regions))
    
    for _ in range(n_transactions):
        category = np.random.choice(categories)
        product = np.random.choice(products[category])
        store = np.random.choice(stores)
        region = store_regions[store]
        
        # Price varies by category
        base_prices = {
            'Electronics': (200, 2000),
            'Clothing': (20, 200),
            'Food & Beverage': (5, 50),
            'Home & Garden': (50, 500),
            'Sports': (30, 300),
            'Books': (10, 50)
        }
        price = np.random.uniform(*base_prices[category])
        
        # Quantity (1-5 items typically)
        quantity = np.random.choice([1, 2, 3, 4, 5], p=[0.4, 0.3, 0.15, 0.1, 0.05])
        
        # Customer ID
        customer_id = np.random.randint(1, 500)
        
        # Transaction date
        transaction_date = np.random.choice(date_range)
        
        # Discount (some transactions have promotions)
        has_promotion = np.random.random() < 0.2
        discount = np.random.uniform(0.1, 0.3) if has_promotion else 0
        promotion_id = np.random.randint(1, 20) if has_promotion else None
        
        total_amount = price * quantity * (1 - discount)
        
        transactions.append({
            'transaction_id': transaction_id,
            'transaction_date': transaction_date,
            'customer_id': customer_id,
            'product_name': product,
            'category': category,
            'store': store,
            'region': region,
            'quantity': quantity,
            'unit_price': round(price, 2),
            'discount': round(discount, 2),
            'total_amount': round(total_amount, 2),
            'promotion_id': promotion_id
        })
        transaction_id += 1
    
    return pd.DataFrame(transactions)

def generate_customer_data(n_customers=500):
    """Generate customer profile data with RFM metrics"""
    customers = []
    
    segments = ['High Value', 'Medium Value', 'Low Value', 'New', 'At Risk']
    
    for customer_id in range(1, n_customers + 1):
        # Recency: days since last purchase (1-90 days)
        recency = np.random.randint(1, 91)
        
        # Frequency: number of purchases in last 90 days (1-20)
        frequency = np.random.randint(1, 21)
        
        # Monetary: total spending (100-5000)
        monetary = np.random.uniform(100, 5000)
        
        # Assign segment based on RFM
        if monetary > 3000 and frequency > 10:
            segment = 'High Value'
        elif monetary < 500 or recency > 60:
            segment = 'At Risk'
        elif frequency < 3:
            segment = 'New'
        elif monetary > 1500:
            segment = 'Medium Value'
        else:
            segment = 'Low Value'
        
        # Customer attributes
        age = np.random.randint(18, 70)
        gender = np.random.choice(['M', 'F', 'Other'])
        
        customers.append({
            'customer_id': customer_id,
            'age': age,
            'gender': gender,
            'recency_days': recency,
            'frequency': frequency,
            'monetary_value': round(monetary, 2),
            'segment': segment,
            'registration_date': datetime.now() - timedelta(days=np.random.randint(30, 365))
        })
    
    return pd.DataFrame(customers)

def generate_product_data():
    """Generate product catalog"""
    categories = ['Electronics', 'Clothing', 'Food & Beverage', 'Home & Garden', 'Sports', 'Books']
    products = []
    product_id = 1
    
    all_products = {
        'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Camera'],
        'Clothing': ['T-Shirt', 'Jeans', 'Jacket', 'Shoes', 'Hat'],
        'Food & Beverage': ['Coffee', 'Tea', 'Snacks', 'Beverages', 'Desserts'],
        'Home & Garden': ['Furniture', 'Decor', 'Tools', 'Plants', 'Lighting'],
        'Sports': ['Bicycle', 'Yoga Mat', 'Dumbbells', 'Running Shoes', 'Tennis Racket'],
        'Books': ['Fiction', 'Non-Fiction', 'Biography', 'Cookbook', 'Children']
    }
    
    for category, product_list in all_products.items():
        for product in product_list:
            base_price = np.random.uniform(20, 500)
            products.append({
                'product_id': product_id,
                'product_name': product,
                'category': category,
                'base_price': round(base_price, 2),
                'supplier': f'Supplier_{np.random.randint(1, 10)}'
            })
            product_id += 1
    
    return pd.DataFrame(products)

def generate_store_data():
    """Generate store information"""
    stores = []
    store_names = ['Store_A', 'Store_B', 'Store_C', 'Store_D', 'Store_E']
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    for i, (store, region) in enumerate(zip(store_names, regions)):
        stores.append({
            'store_id': i + 1,
            'store_name': store,
            'region': region,
            'size_sqft': np.random.randint(2000, 10000),
            'opening_date': datetime.now() - timedelta(days=np.random.randint(365, 1825))
        })
    
    return pd.DataFrame(stores)

def generate_campaign_data():
    """Generate marketing campaign data"""
    campaigns = []
    campaign_types = ['Email', 'SMS', 'App Push', 'Social Media', 'In-Store']
    
    for campaign_id in range(1, 21):
        campaign_type = np.random.choice(campaign_types)
        start_date = datetime.now() - timedelta(days=np.random.randint(1, 60))
        end_date = start_date + timedelta(days=np.random.randint(7, 30))
        
        cost = np.random.uniform(500, 5000)
        revenue = cost * np.random.uniform(1.5, 5.0)  # ROI between 1.5x and 5x
        
        campaigns.append({
            'campaign_id': campaign_id,
            'campaign_name': f'{campaign_type}_Campaign_{campaign_id}',
            'campaign_type': campaign_type,
            'start_date': start_date,
            'end_date': end_date,
            'cost': round(cost, 2),
            'revenue': round(revenue, 2),
            'roi': round((revenue - cost) / cost * 100, 2)
        })
    
    return pd.DataFrame(campaigns)

def generate_inventory_data():
    """Generate inventory levels"""
    inventory = []
    
    categories = ['Electronics', 'Clothing', 'Food & Beverage', 'Home & Garden', 'Sports', 'Books']
    all_products = {
        'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Camera'],
        'Clothing': ['T-Shirt', 'Jeans', 'Jacket', 'Shoes', 'Hat'],
        'Food & Beverage': ['Coffee', 'Tea', 'Snacks', 'Beverages', 'Desserts'],
        'Home & Garden': ['Furniture', 'Decor', 'Tools', 'Plants', 'Lighting'],
        'Sports': ['Bicycle', 'Yoga Mat', 'Dumbbells', 'Running Shoes', 'Tennis Racket'],
        'Books': ['Fiction', 'Non-Fiction', 'Biography', 'Cookbook', 'Children']
    }
    
    stores = ['Store_A', 'Store_B', 'Store_C', 'Store_D', 'Store_E']
    
    product_id = 1
    for category, product_list in all_products.items():
        for product in product_list:
            for store in stores:
                # Current stock level
                current_stock = np.random.randint(0, 200)
                
                # Reorder point (typically 20-30% of max)
                reorder_point = np.random.randint(20, 50)
                
                # Max capacity
                max_capacity = np.random.randint(150, 300)
                
                # Days of supply (based on average daily sales)
                avg_daily_sales = np.random.uniform(2, 10)
                days_of_supply = current_stock / avg_daily_sales if avg_daily_sales > 0 else 0
                
                # Status flags
                is_overstock = current_stock > max_capacity * 0.9
                is_understock = current_stock < reorder_point
                is_slow_moving = avg_daily_sales < 3
                
                inventory.append({
                    'inventory_id': len(inventory) + 1,
                    'product_id': product_id,
                    'product_name': product,
                    'category': category,
                    'store': store,
                    'current_stock': current_stock,
                    'reorder_point': reorder_point,
                    'max_capacity': max_capacity,
                    'avg_daily_sales': round(avg_daily_sales, 2),
                    'days_of_supply': round(days_of_supply, 1),
                    'is_overstock': is_overstock,
                    'is_understock': is_understock,
                    'is_slow_moving': is_slow_moving
                })
            product_id += 1
    
    return pd.DataFrame(inventory)

def create_database():
    """Create SQLite database and load all data"""
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    db_path = 'data/sample_data.db'
    
    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    
    # Generate and save all datasets
    print("Generating sales data...")
    sales_df = generate_sales_data()
    sales_df.to_sql('sales', conn, if_exists='replace', index=False)
    
    print("Generating customer data...")
    customer_df = generate_customer_data()
    customer_df.to_sql('customers', conn, if_exists='replace', index=False)
    
    print("Generating product data...")
    product_df = generate_product_data()
    product_df.to_sql('products', conn, if_exists='replace', index=False)
    
    print("Generating store data...")
    store_df = generate_store_data()
    store_df.to_sql('stores', conn, if_exists='replace', index=False)
    
    print("Generating campaign data...")
    campaign_df = generate_campaign_data()
    campaign_df.to_sql('campaigns', conn, if_exists='replace', index=False)
    
    print("Generating inventory data...")
    inventory_df = generate_inventory_data()
    inventory_df.to_sql('inventory', conn, if_exists='replace', index=False)
    
    conn.close()
    
    # Also save as CSV for easy inspection
    print("Saving CSV files...")
    sales_df.to_csv('data/sales.csv', index=False)
    customer_df.to_csv('data/customers.csv', index=False)
    product_df.to_csv('data/products.csv', index=False)
    store_df.to_csv('data/stores.csv', index=False)
    campaign_df.to_csv('data/campaigns.csv', index=False)
    inventory_df.to_csv('data/inventory.csv', index=False)
    
    print(f"\n✅ Database created successfully at {db_path}")
    print(f"📊 Generated {len(sales_df)} sales transactions")
    print(f"👥 Generated {len(customer_df)} customer profiles")
    print(f"📦 Generated {len(product_df)} products")
    print(f"🏪 Generated {len(store_df)} stores")
    print(f"📢 Generated {len(campaign_df)} campaigns")
    print(f"📋 Generated {len(inventory_df)} inventory records")

if __name__ == '__main__':
    create_database()

