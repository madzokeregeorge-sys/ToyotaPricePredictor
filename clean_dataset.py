"""
Optimized Data Cleaning Script for Toyota Car Dataset
Prepares data for Llama 3 fine-tuning with focus on:
- Duplicate removal
- Mileage field correction
- Dataset balancing
- Memory-efficient text formatting
- AI-ready output format
"""

import pandas as pd
import json
import re
from collections import Counter


def fix_mileage(mileage_value, year_value):
    """
    Fix concatenated mileage values (e.g., 202294100 -> 94100)
    """
    if pd.isna(mileage_value) or pd.isna(year_value):
        return None
    
    mileage_str = str(int(mileage_value))
    year_str = str(int(year_value))
    
    # If mileage starts with year, remove it
    if mileage_str.startswith(year_str):
        fixed = mileage_str[len(year_str):]
        return int(fixed) if fixed else None
    
    return int(mileage_value)


def clean_text(text):
    """
    Remove unnecessary characters and jargon to save memory
    """
    if not isinstance(text, str) or not text:
        return ""
    
    # Remove phone numbers (SA format)
    text = re.sub(r'\b0\d{2}\s?\d{3}\s?\d{4}\b', '', text)
    
    # Remove common sales jargon
    jargon_patterns = [
        r'finance available',
        r'zero deposit',
        r'trade-?ins? welcome',
        r'contact (me|us)',
        r'call now',
        r'whatsapp',
        r'best price',
        r'negotiable',
        r'must see',
        r'urgent sale',
        r'bargain',
        r'sponsored',
        r'\d+\.?\d*\s*reviews?',
    ]
    
    for pattern in jargon_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    # Remove special characters except basic punctuation
    text = re.sub(r'[^a-zA-Z0-9\s.,\-]', ' ', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def extract_model_group(title):
    """
    Extract model name for balancing
    """
    if not isinstance(title, str):
        return 'Other'
    
    title_lower = title.lower()
    
    # Priority order matters - check specific models first
    models = [
        'hilux',
        'fortuner', 
        'corolla',
        'land cruiser',
        'prado',
        'quantum',
        'starlet',
        'avanza',
        'rush',
        'etios',
        'yaris',
        'camry',
        'rav4',
        'c-hr',
        'urban cruiser',
        'rumion',
        'vitz',
        'prius',
        'agya'
    ]
    
    for model in models:
        if model in title_lower:
            return model.title()
    
    return 'Other'


def clean_car_data(input_file="toyota_large_dataset.json", output_file="toyota_cleaned.csv"):
    """
    Main cleaning function
    """
    print("="*60)
    print("Toyota Dataset Cleaning for Llama 3 Fine-tuning")
    print("="*60)
    
    # 1. Load JSON data
    print("\n[1/7] Loading dataset...")
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    print(f"   Loaded {len(df)} entries")
    
    # 2. Convert to numeric and fix mileage
    print("\n[2/7] Fixing data types and mileage concatenation...")
    df['price'] = pd.to_numeric(df.get('price_text_numeric', df.get('price')), errors='coerce')
    df['year'] = pd.to_numeric(df.get('year'), errors='coerce')
    
    # Fix concatenated mileage
    df['mileage_fixed'] = df.apply(
        lambda row: fix_mileage(row.get('mileage'), row.get('year')), 
        axis=1
    )
    df['mileage'] = df['mileage_fixed']
    
    initial_count = len(df)
    
    # 3. Remove entries without essential fields
    print("\n[3/7] Removing incomplete entries...")
    df = df.dropna(subset=['price', 'year', 'title'])
    print(f"   Removed {initial_count - len(df)} entries without price/year/title")
    
    # 4. Remove outliers
    print("\n[4/7] Removing outliers...")
    before_outliers = len(df)
    
    # Price: R50k - R2.5M (realistic SA market range)
    df = df[(df['price'] >= 50000) & (df['price'] <= 2500000)]
    
    # Mileage: < 500,000 km (reasonable for used cars)
    df = df[(df['mileage'].isna()) | (df['mileage'] <= 500000)]
    
    # Year: 2016-2025 (as per original scraping criteria)
    df = df[(df['year'] >= 2016) & (df['year'] <= 2025)]
    
    print(f"   Removed {before_outliers - len(df)} outliers")
    
    # 5. Remove duplicates
    print("\n[5/7] Removing duplicates...")
    before_dedup = len(df)
    
    # Create unique key based on title, price, year, mileage
    df['unique_key'] = (
        df['title'].fillna('').str.lower() + '_' +
        df['price'].astype(str) + '_' +
        df['year'].astype(str) + '_' +
        df['mileage'].fillna(0).astype(str)
    )
    
    df = df.drop_duplicates(subset='unique_key', keep='first')
    df = df.drop(columns=['unique_key'])
    
    print(f"   Removed {before_dedup - len(df)} duplicates")
    
    # 6. Clean text fields
    print("\n[6/7] Cleaning text fields...")
    df['title_clean'] = df['title'].apply(clean_text)
    df['location_clean'] = df.get('location', '').apply(clean_text)
    
    # Extract model group for balancing
    df['model_group'] = df['title_clean'].apply(extract_model_group)
    
    # 7. Balance dataset
    print("\n[7/7] Balancing dataset by model...")
    print("\nModel distribution before balancing:")
    print(df['model_group'].value_counts())
    
    # Stratified sampling: max 300 per model to prevent bias
    max_per_model = 300
    df_balanced = df.groupby('model_group').apply(
        lambda x: x.sample(n=min(len(x), max_per_model), random_state=42)
    ).reset_index(drop=True)
    
    print(f"\nModel distribution after balancing:")
    print(df_balanced['model_group'].value_counts())
    
    # 8. Create final clean dataset with only necessary columns
    print("\n[8/8] Creating final dataset...")
    
    final_df = pd.DataFrame({
        'title': df_balanced['title_clean'],
        'model': df_balanced['model_group'],
        'year': df_balanced['year'].astype(int),
        'price': df_balanced['price'].astype(int),
        'mileage': df_balanced['mileage'].fillna(0).astype(int),
        'transmission': df_balanced.get('transmission', '').fillna('Unknown'),
        'fuel_type': df_balanced.get('fuel_type', '').fillna('Unknown'),
        'location': df_balanced['location_clean'].fillna('Unknown'),
    })
    
    # Remove any remaining rows with empty titles
    final_df = final_df[final_df['title'].str.len() > 0]
    
    # Save to CSV
    final_df.to_csv(output_file, index=False)
    
    print("\n" + "="*60)
    print("✅ Cleaning Complete!")
    print("="*60)
    print(f"Final dataset: {len(final_df)} entries")
    print(f"Saved to: {output_file}")
    print(f"\nDataset Statistics:")
    print(f"  Price range: R{final_df['price'].min():,} - R{final_df['price'].max():,}")
    print(f"  Average price: R{final_df['price'].mean():,.0f}")
    print(f"  Year range: {final_df['year'].min()} - {final_df['year'].max()}")
    print(f"  Models: {final_df['model'].nunique()} unique")
    print("="*60)
    
    # Show sample
    print("\nSample entries:")
    print(final_df.head(3).to_string(index=False))
    
    return final_df


if __name__ == "__main__":
    clean_car_data()
