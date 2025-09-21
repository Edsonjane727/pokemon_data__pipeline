# scripts/create_schema.py
import sqlite3
import os

def create_database_schema():
    """Create the database schema the client requested"""
    os.makedirs("db", exist_ok=True)
    conn = sqlite3.connect('db/pokemon_market.db')
    
    # Drop existing tables to start fresh
    drop_schema = """
    DROP TABLE IF EXISTS fact_sales_scp;
    DROP TABLE IF EXISTS fact_price_tcg;
    DROP TABLE IF EXISTS dim_product;
    DROP TABLE IF EXISTS dim_group;
    DROP TABLE IF EXISTS dim_category;
    """
    
    conn.executescript(drop_schema)
    print("✅ Dropped existing tables")
    
    # Create tables - UPDATED SCHEMA
    schema = """
    -- Product catalog from TCGCSV
    CREATE TABLE IF NOT EXISTS dim_product (
        productId INTEGER PRIMARY KEY,
        name TEXT,
        cleanName TEXT,
        categoryId INTEGER,
        groupId INTEGER,
        url TEXT,
        imageUrl TEXT,
        modified TEXT
    );
    
    -- Daily market prices from TCGCSV
    CREATE TABLE IF NOT EXISTS fact_price_tcg (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        productId INTEGER,
        date TEXT,
        marketPrice REAL,
        FOREIGN KEY (productId) REFERENCES dim_product (productId)
    );
    
    -- Sales data from SCP - UPDATED to match API response structure
    CREATE TABLE IF NOT EXISTS fact_sales_scp (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT,
        set_name TEXT,
        console_name TEXT,
        loose_price REAL,
        cib_price REAL,
        new_price REAL,
        release_date TEXT,
        product_id TEXT,
        last_updated TEXT
    );
    """
    
    conn.executescript(schema)
    print("✅ Database schema created successfully!")
    
    # Show table structure
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("\n📋 Tables created:")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Show fact_sales_scp columns
    cursor.execute("PRAGMA table_info(fact_sales_scp);")
    columns = cursor.fetchall()
    print("\n📊 fact_sales_scp columns:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    conn.close()

if __name__ == "__main__":
    create_database_schema()