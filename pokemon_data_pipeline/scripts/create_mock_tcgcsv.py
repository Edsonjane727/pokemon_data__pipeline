# scripts/create_mock_tcgcsv.py
import pandas as pd
import os

def create_mock_tcgcsv_data():
    """Create mock TCGCSV data for development"""
    os.makedirs("data/tcgcsv", exist_ok=True)
    
    # Mock category data
    categories = [
        {'categoryId': 1, 'name': 'Magic', 'displayName': 'Magic: The Gathering', 'modified': '2024-01-01'},
        {'categoryId': 2, 'name': 'Yugioh', 'displayName': 'Yu-Gi-Oh!', 'modified': '2024-01-01'},
        {'categoryId': 3, 'name': 'Pokemon', 'displayName': 'Pokémon', 'modified': '2024-01-01'},
        {'categoryId': 4, 'name': 'FleshAndBlood', 'displayName': 'Flesh and Blood', 'modified': '2024-01-01'}
    ]
    category_df = pd.DataFrame(categories)
    
    # Mock group data (sets)
    groups = [
        {'groupId': 101, 'categoryId': 3, 'name': 'Scarlet & Violet Base Set', 'abbreviation': 'SVI'},
        {'groupId': 102, 'categoryId': 3, 'name': 'Evolving Skies', 'abbreviation': 'EVS'},
        {'groupId': 103, 'categoryId': 3, 'name': 'Crown Zenith', 'abbreviation': 'CZ'},
        {'groupId': 104, 'categoryId': 3, 'name': 'Celebrations', 'abbreviation': 'CEL'}
    ]
    group_df = pd.DataFrame(groups)
    
    # Mock product data
    products = [
        {'productId': 1001, 'groupId': 101, 'name': 'Pikachu Illustrator', 'cleanName': 'pikachu illustrator', 'number': '001'},
        {'productId': 1002, 'groupId': 102, 'name': 'Charizard VMAX', 'cleanName': 'charizard vmax', 'number': '002'},
        {'productId': 1003, 'groupId': 103, 'name': 'Mewtwo VSTAR', 'cleanName': 'mewtwo vstar', 'number': '003'}
    ]
    product_df = pd.DataFrame(products)
    
    # Mock price data
    prices = [
        {'productId': 1001, 'date': '2024-09-20', 'marketPrice': 15.99},
        {'productId': 1002, 'date': '2024-09-20', 'marketPrice': 89.99},
        {'productId': 1003, 'date': '2024-09-20', 'marketPrice': 45.50}
    ]
    price_df = pd.DataFrame(prices)
    
    print("✅ Mock TCGCSV data created!")
    
    return {
        'category.csv': category_df,
        'group.csv': group_df,
        'product.csv': product_df,
        'price.csv': price_df
    }

if __name__ == "__main__":
    create_mock_tcgcsv_data()