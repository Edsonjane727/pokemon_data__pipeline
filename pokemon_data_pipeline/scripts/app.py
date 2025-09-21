# scripts/app.py - COMPLETE FIXED VERSION
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv
import os
from datetime import datetime
import sqlite3
import sys

# Add the scripts directory to Python path
scripts_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(scripts_dir)

# Load environment variables with absolute path
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(base_dir, 'creds', '.env')
load_dotenv(dotenv_path=env_path)

# Import local modules
from scp_integration import fetch_scp_sales
from tcgcsv_handler import load_tcgcsv_data

def setup_database():
    """Set up database connection"""
    conn = sqlite3.connect('db/pokemon_market.db')
    return conn

def clean_data(df):
    """Clean the DataFrame before uploading - handle NaN values"""
    # Replace NaN values with None for database and empty strings for Google Sheets
    df_clean = df.copy()
    
    # For price columns, convert to integer (pennies) or None
    price_columns = ['loose_price', 'cib_price', 'new_price']
    for col in price_columns:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].apply(
                lambda x: int(x) if pd.notnull(x) and str(x).strip() != '' else None
            )
    
    # For other columns, replace NaN with None
    for col in df_clean.columns:
        df_clean[col] = df_clean[col].where(pd.notnull(df_clean[col]), None)
    
    return df_clean

def upload_to_google_sheets(df, sheet_id="1mNAtT4308TkH5UXrXmlwGdyj0f6nwJhaeUVIZ3PdcUs"):
    """Upload DataFrame to Google Sheets"""
    try:
        # Google Sheets setup
        SERVICE_ACCOUNT_FILE = os.getenv('SERVICE_ACCOUNT_FILE')
        scope = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
        creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scope)
        client = gspread.authorize(creds)
        
        # Open existing sheet
        sheet = client.open_by_key(sheet_id)
        worksheet = sheet.get_worksheet(0)
        
        # Clean data for Google Sheets (replace NaN/None with empty strings)
        df_sheets = df.fillna('')
        
        # Prepare data for upload
        headers = [df_sheets.columns.tolist()]
        values = df_sheets.values.tolist()
        all_data = headers + values
        
        # Update the sheet
        worksheet.update(range_name='A1', values=all_data)
        print(f"✅ Data uploaded to Google Sheets!")
        print(f"📊 Sheet URL: {sheet.url}")
        
        return sheet.url
        
    except Exception as e:
        print(f"❌ Google Sheets error: {e}")
        return None

def main():
    print("🚀 Pokémon Data Pipeline - FINAL")
    print("=" * 50)
    
    # Check TCGCSV availability
    print("Checking TCGCSV availability...")
    load_tcgcsv_data()
    
    # 1. Fetch real data from PriceCharting API
    print("\n1. Fetching real data from PriceCharting API...")
    priority_sets = ["Scarlet & Violet Base Set", "Evolving Skies", "Crown Zenith", "Celebrations"]
    
    all_data = []
    for set_name in priority_sets:
        set_df = fetch_scp_sales(set_name, days=30)
        if not set_df.empty:
            all_data.append(set_df)
            print(f"   ✅ {set_name}: {len(set_df)} products")
        else:
            print(f"   ❌ {set_name}: No data returned")
    
    if not all_data:
        print("❌ No data fetched from any set. Using mock data...")
        from create_mock_tcgcsv import create_mock_tcgcsv_data
        mock_data = create_mock_tcgcsv_data()
        sales_df = mock_data['product.csv']
    else:
        sales_df = pd.concat(all_data, ignore_index=True)
    
    # Clean the data before processing
    sales_df = clean_data(sales_df)
    # DEBUG: Show the columns we're working with
    print(f"DataFrame columns: {sales_df.columns.tolist()}")

    # 2. Save local backup
    print("\n2. Saving local backup...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    csv_path = f"data/processed/pokemon_sales_{timestamp}.csv"
    sales_df.to_csv(csv_path, index=False)
    print(f"   ✅ Backup saved: {csv_path}")
    
    # 3. Upload to Google Sheets
    print("\n3. Uploading to Google Sheets...")
    sheet_url = upload_to_google_sheets(sales_df)
    
    # 4. Load into database
    print("\n4. Loading into database...")
    conn = setup_database()

    # Map DataFrame columns to database columns
    column_mapping = {
        'product_name': 'product_name',
        'set_name': 'set_name', 
        'console_name': 'console_name',
        'loose_price': 'loose_price',
        'cib_price': 'cib_price',
        'new_price': 'new_price',
        'release_date': 'release_date',
        'product_id': 'product_id',
        'last_updated': 'last_updated'
    }

    # Keep only columns that exist in both
    columns_to_keep = []
    for df_col, db_col in column_mapping.items():
        if df_col in sales_df.columns:
            columns_to_keep.append(df_col)
        else:
            print(f"⚠️  Column '{df_col}' not found in DataFrame")

    print(f"Columns to insert: {columns_to_keep}")

    if columns_to_keep:
        sales_df_db = sales_df[columns_to_keep].copy()
        sales_df_db.to_sql('fact_sales_scp', conn, if_exists='append', index=False)
        print(f"✅ Inserted {len(sales_df_db)} records into database")
    else:
        print("❌ No matching columns found for database insertion")
    
    conn.close()
    print("   ✅ Data loaded into database")
    
    # 5. Final report
    print("\n" + "=" * 50)
    print("🎉 PIPELINE COMPLETE!")
    print(f"📊 Total records processed: {len(sales_df)}")
    print(f"💾 Local backup: {csv_path}")
    if sheet_url:
        print(f"🌐 Google Sheet: {sheet_url}")
    print("=" * 50)

if __name__ == "__main__":
    main()