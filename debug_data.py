import pandas as pd
import json

def debug_cleaning(input_file="toyota_large_dataset.json"):
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    print(f"Initial count: {len(df)}")
    
    # Check missing fields
    df['price_num'] = pd.to_numeric(df.get('price_text_numeric', df.get('price')), errors='coerce')
    df['year_num'] = pd.to_numeric(df.get('year'), errors='coerce')
    
    missing_price = df['price_num'].isna().sum()
    missing_year = df['year_num'].isna().sum()
    missing_title = df['title'].isna().sum()
    
    print(f"Missing price: {missing_price}")
    print(f"Missing year: {missing_year}")
    print(f"Missing title: {missing_title}")
    
    df_dropped_na = df.dropna(subset=['price_num', 'year_num', 'title'])
    print(f"Count after dropna: {len(df_dropped_na)}")
    
    # Check outliers
    price_outliers = ((df_dropped_na['price_num'] < 50000) | (df_dropped_na['price_num'] > 2500000)).sum()
    year_outliers = ((df_dropped_na['year_num'] < 2016) | (df_dropped_na['year_num'] > 2025)).sum()
    
    print(f"Price outliers (<50k or >2.5M): {price_outliers}")
    print(f"Year outliers (<2016 or >2025): {year_outliers}")
    
    df_no_outliers = df_dropped_na[
        (df_dropped_na['price_num'] >= 50000) & 
        (df_dropped_na['price_num'] <= 2500000) &
        (df_dropped_na['year_num'] >= 2016) & 
        (df_dropped_na['year_num'] <= 2025)
    ]
    print(f"Count after outliers: {len(df_no_outliers)}")
    
    # Check duplicates
    df_no_outliers['unique_key'] = (
        df_no_outliers['title'].fillna('').str.lower() + '_' +
        df_no_outliers['price_num'].astype(str) + '_' +
        df_no_outliers['year_num'].astype(str) + '_' +
        df_no_outliers['mileage'].fillna(0).astype(str)
    )
    duplicates = df_no_outliers.duplicated(subset='unique_key').sum()
    print(f"Duplicates: {duplicates}")

if __name__ == "__main__":
    debug_cleaning()
