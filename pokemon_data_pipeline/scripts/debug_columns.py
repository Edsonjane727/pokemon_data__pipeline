# scripts/debug_columns.py
from scp_integration import fetch_scp_sales
import pandas as pd

# Test what columns we get from the API
test_sets = ["Scarlet & Violet Base Set", "Evolving Skies"]

all_data = []
for set_name in test_sets:
    set_df = fetch_scp_sales(set_name, days=30)
    if not set_df.empty:
        print(f"\n{set_name} columns:")
        print(set_df.columns.tolist())
        all_data.append(set_df)

if all_data:
    combined_df = pd.concat(all_data, ignore_index=True)
    print(f"\nAll columns: {combined_df.columns.tolist()}")
else:
    print("No data received")