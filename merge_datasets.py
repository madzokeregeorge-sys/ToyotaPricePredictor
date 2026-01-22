import json
import pandas as pd
import os
import re

def merge_datasets():
    print("🔄 Merging datasets with robust descriptions...")
    
    master_data = []
    
    # 1. Load cars.co.za data
    if os.path.exists('toyota_large_dataset.json'):
        with open('toyota_large_dataset.json', 'r') as f:
            cars_data = json.load(f)
            for d in cars_data:
                price = d.get('price_text_numeric', d.get('price'))
                year = d.get('year')
                mileage = d.get('mileage')
                desc = d.get('title', 'Unknown')
                
                if price and year:
                    master_data.append({
                        'title': desc,
                        'price': int(price),
                        'year': int(year),
                        'mileage': int(mileage) if mileage else 0,
                        'source': 'cars.co.za',
                        'location': d.get('location', 'Unknown'),
                        'full_description': desc
                    })
    
    # 2. Load autotrader.co.za data
    if os.path.exists('toyota_autotrader_dataset.json'):
        with open('toyota_autotrader_dataset.json', 'r') as f:
            auto_data = json.load(f)
            for d in auto_data:
                full_text = d.get('full_text', '')
                parts = [p.strip() for p in full_text.split('|') if p.strip()]
                
                desc = d.get('title', 'Unknown')
                # Find the part containing "Toyota"
                for i, part in enumerate(parts):
                    if "Toyota" in part:
                        # Combine with the next part if it exists (usually the variant)
                        desc = part
                        if i + 1 < len(parts):
                            desc += " " + parts[i+1]
                        break
                
                master_data.append({
                    'title': d.get('title', 'Unknown'),
                    'price': d.get('price'),
                    'year': d.get('year'),
                    'mileage': d.get('mileage', 0),
                    'source': 'autotrader.co.za',
                    'location': d.get('location', 'Unknown'),
                    'full_description': desc
                })
    
    print(f"Total raw entries: {len(master_data)}")
    
    # 3. Deduplicate
    df = pd.DataFrame(master_data)
    initial_len = len(df)
    
    df['dedup_key'] = (
        df['title'].str.lower().str.replace(r'[^\w]', '', regex=True) + 
        df['price'].astype(str) + 
        df['year'].astype(str) + 
        df['mileage'].astype(str)
    )
    
    df = df.drop_duplicates(subset='dedup_key', keep='first')
    df = df.drop(columns=['dedup_key'])
    
    print(f"Removed {initial_len - len(df)} duplicates.")
    print(f"Final master dataset size: {len(df)}")
    
    # 4. Save
    df.to_json('toyota_master_dataset.json', orient='records', indent=2)
    print("✅ Saved to toyota_master_dataset.json")

if __name__ == "__main__":
    merge_datasets()
