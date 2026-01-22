import pandas as pd
import json
import re
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

def fix_mileage(row):
    """
    Fix concatenated mileage values (e.g., 202294100 -> 94100)
    """
    mileage = row.get('mileage')
    year = row.get('year')
    
    if pd.isna(mileage) or pd.isna(year):
        return mileage
    
    mileage_str = str(int(mileage))
    year_str = str(int(year))
    
    # If mileage starts with year, it's likely concatenated
    if mileage_str.startswith(year_str) and len(mileage_str) > 4:
        fixed = mileage_str[len(year_str):]
        return int(fixed) if fixed else 0
    
    return mileage

def extract_from_text(row):
    """
    Try to extract missing fields from full_text
    """
    text = row.get('full_text', '')
    if not text:
        return row
    
    # Extract year if missing
    if pd.isna(row.get('year')):
        year_match = re.search(r'(20[12]\d)', text)
        if year_match:
            row['year'] = int(year_match.group(1))
            
    # Extract price if missing
    if pd.isna(row.get('price_text_numeric')):
        price_match = re.search(r'R\s*([\d,\s]+)', text)
        if price_match:
            numbers = re.findall(r'\d+', price_match.group(1).replace(' ', '').replace(',', ''))
            if numbers:
                row['price_text_numeric'] = int(''.join(numbers))
                
    # Extract mileage if missing or huge
    if pd.isna(row.get('mileage')) or row.get('mileage', 0) > 1000000:
        km_match = re.search(r'([\d,\s]+)\s*[Kk]m', text)
        if km_match:
            numbers = re.findall(r'\d+', km_match.group(1).replace(' ', '').replace(',', ''))
            if numbers:
                row['mileage'] = int(''.join(numbers))
                
    return row

def run_pipeline(input_file="toyota_master_dataset.json"):
    print("🚀 Starting Toyota Data Pipeline...")
    
    # 1. Load Data
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    print(f"Initial entries: {len(df)}")
    
    # 2. Initial Extraction/Fixing
    print("🔧 Fixing mileage and extracting missing fields...")
    df = df.apply(extract_from_text, axis=1)
    df['mileage'] = df.apply(fix_mileage, axis=1)
    
    # 3. Cleaning & Filtering
    print("🧹 Cleaning and filtering...")
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    df['mileage'] = pd.to_numeric(df['mileage'], errors='coerce')
    
    # Drop rows without essential info
    df = df.dropna(subset=['price', 'year', 'title'])
    
    # Realistic filters for SA market
    df = df[(df['price'] >= 30000) & (df['price'] <= 3000000)]
    df = df[(df['year'] >= 2010) & (df['year'] <= 2025)]
    df = df[df['mileage'] <= 600000]
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['title', 'price', 'year', 'mileage'])
    
    print(f"Cleaned entries: {len(df)}")
    
    # 4. EDA Visualizations
    print("📊 Generating EDA plots...")
    sns.set_theme(style="whitegrid")
    
    # Price Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['price'], bins=50, kde=True, color='blue')
    plt.title('Toyota Price Distribution (ZAR)')
    plt.savefig('eda_price_dist.png')
    
    # Price vs Year
    plt.figure(figsize=(12, 6))
    sns.boxplot(x='year', y='price', data=df)
    plt.xticks(rotation=45)
    plt.title('Price vs Year')
    plt.savefig('eda_price_year.png')
    
    # 5. Prepare Training Data (Alpaca Format)
    print("🤖 Preparing Llama 3 training data...")
    training_data = []
    for _, row in df.iterrows():
        description = f"{int(row['year'])} {row['title']} with {int(row['mileage']):,} km"
        if pd.notna(row.get('location')):
            description += f" in {row['location']}"
            
        training_data.append({
            "instruction": "Predict the fair market price for this Toyota vehicle in South Africa.",
            "input": description,
            "output": f"The estimated price is R {int(row['price']):,}"
        })
        
    with open('toyota_training_alpaca.json', 'w', encoding='utf-8') as f:
        json.dump(training_data, f, indent=2, ensure_ascii=False)
        
    print(f"✅ Pipeline complete! Saved {len(training_data)} training examples.")
    print(f"📈 EDA plots saved: eda_price_dist.png, eda_price_year.png")

if __name__ == "__main__":
    run_pipeline()
