import pandas as pd
import json
import os

def final_cleanup(input_file="toyota_master_dataset.json", output_file="toyota_cleaned_master.json"):
    print(f"🧹 Starting Final Data Cleanup on {input_file}...")
    
    if not os.path.exists(input_file):
        print(f"❌ Error: {input_file} not found.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    initial_count = len(df)
    
    # 1. Cast to numeric and handle errors
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    df['mileage'] = pd.to_numeric(df['mileage'], errors='coerce')
    
    # 2. Filter unrealistic prices (R30k to R3M)
    # We use .copy() to avoid SettingWithCopyWarning later
    df = df[(df['price'] >= 30000) & (df['price'] <= 3000000)].copy()
    
    # 3. Filter unrealistic mileages (0 to 500k km)
    df = df[(df['mileage'] >= 0) & (df['mileage'] <= 500000)].copy()
    
    # 4. Filter years (2015 to 2025)
    df = df[(df['year'] >= 2015) & (df['year'] <= 2025)].copy()
    
    # 5. Remove any rows with NaN in critical columns
    df = df.dropna(subset=['price', 'year', 'mileage', 'title']).copy()
    
    # 6. Model Balancing
    def extract_model(title):
        title = str(title).lower()
        models = ['hilux', 'fortuner', 'corolla', 'starlet', 'urban cruiser', 'rav4', 'land cruiser', 'prado', 'quantum', 'vitz', 'etios', 'avanza', 'rush', 'rumion', 'agya', 'yaris', 'camry', 'c-hr', 'cross']
        for m in models:
            if m in title:
                if m == 'cross' or m == 'corolla':
                    if 'cross' in title: return 'Corolla Cross'
                    return 'Corolla'
                return m.title()
        return 'Other'

    df['model_group'] = df['title'].apply(extract_model)
    
    # Cap at 600 per model to ensure balance
    df = df.groupby('model_group').apply(lambda x: x.sample(n=min(len(x), 600), random_state=42)).reset_index(drop=True)
    
    final_count = len(df)
    print(f"✅ Cleanup Complete!")
    print(f"   Initial entries: {initial_count}")
    print(f"   Final entries: {final_count}")
    print(f"   Removed {initial_count - final_count} entries.")
    
    # Save cleaned data
    df.to_json(output_file, orient='records', indent=2)
    print(f"💾 Saved to {output_file}")

if __name__ == "__main__":
    final_cleanup()
