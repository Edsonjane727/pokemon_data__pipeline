# scripts/scp_integration.py
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

# Get the absolute path to the .env file
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(base_dir, 'creds', '.env')

print(f"Loading .env from: {env_path}")
load_dotenv(dotenv_path=env_path)

def fetch_scp_sales(set_name, days=30):
    """Fetch sales data from PriceCharting API for a specific set"""
    API_KEY = os.getenv('SCP_API_KEY')
    endpoint = "https://www.pricecharting.com/api/products"
    
    print(f"API Key from env: {API_KEY is not None}")
    
    if not API_KEY:
        print("❌ ERROR: API_KEY not found in environment variables")
        return pd.DataFrame()
    
    params = {
        't': API_KEY,
        'q': set_name,
        'console-name': 'Pokemon Card'
    }
    
    print(f"   Fetching {set_name}...")
    print(f"   Using API key: {API_KEY[:10]}...")
    
    try:
        response = requests.get(endpoint, params=params, timeout=30)
        print(f"   Response status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   API Error: {response.text[:200]}...")
            return pd.DataFrame()
        
        data = response.json()
        print(f"   Response data keys: {list(data.keys())}")
        
        if 'products' in data:
            products = data['products']
            print(f"      Found {len(products)} products")
            
            sales_data = []
            for product in products:
                sales_data.append({
                    'product_name': product.get('product-name'),
                    'set_name': set_name,
                    'console_name': product.get('console-name'),
                    'loose_price': product.get('loose-price'),
                    'cib_price': product.get('cib-price'),
                    'new_price': product.get('new-price'),
                    'release_date': product.get('release-date'),
                    'product_id': product.get('id'),
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
            
            return pd.DataFrame(sales_data)
        else:
            print(f"      No 'products' key in response: {data}")
            return pd.DataFrame()
            
    except Exception as e:
        print(f"      Error fetching {set_name}: {str(e)}")
        return pd.DataFrame()

if __name__ == "__main__":
    print("Testing SCP Integration...")
    
    API_KEY = os.getenv('SCP_API_KEY')
    print(f"API Key available: {API_KEY is not None}")
    if API_KEY:
        print(f"Key starts with: {API_KEY[:10]}...")
    
    df = fetch_scp_sales("charizard", days=30)
    
    if not df.empty:
        print(f"✅ Success! Found {len(df)} products")
        print(df[['product_name', 'set_name', 'loose_price']].head())
    else:
        print("❌ No data returned")