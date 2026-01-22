import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json

def perform_eda(input_file="toyota_large_dataset.json"):
    # Load and basic cleaning
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    df['price'] = pd.to_numeric(df.get('price_text_numeric', df.get('price')), errors='coerce')
    df['year'] = pd.to_numeric(df.get('year'), errors='coerce')
    df['mileage'] = pd.to_numeric(df.get('mileage'), errors='coerce')
    
    # Filter valid entries
    df = df.dropna(subset=['price', 'year', 'title'])
    df = df[(df['price'] >= 50000) & (df['price'] <= 2500000)]
    df = df[(df['year'] >= 2016) & (df['year'] <= 2025)]
    
    print(f"Valid entries for EDA: {len(df)}")
    
    # 1. Price Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['price'], bins=50, kde=True)
    plt.title('Toyota Price Distribution (SA Market)')
    plt.xlabel('Price (ZAR)')
    plt.ylabel('Frequency')
    plt.savefig('price_distribution.png')
    print("Saved price_distribution.png")
    
    # 2. Price vs Year
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='year', y='price', data=df)
    plt.title('Price vs Year')
    plt.xlabel('Year')
    plt.ylabel('Price (ZAR)')
    plt.savefig('price_vs_year.png')
    print("Saved price_vs_year.png")
    
    # 3. Price vs Mileage
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='mileage', y='price', data=df, alpha=0.5)
    plt.title('Price vs Mileage')
    plt.xlabel('Mileage (km)')
    plt.ylabel('Price (ZAR)')
    plt.savefig('price_vs_mileage.png')
    print("Saved price_vs_mileage.png")
    
    # 4. Top Models
    def extract_model(title):
        models = ['Hilux', 'Fortuner', 'Corolla', 'Prado', 'Land Cruiser', 'Quantum', 'Starlet', 'Avanza', 'Rav4']
        for m in models:
            if m.lower() in title.lower():
                return m
        return 'Other'
    
    df['model_group'] = df['title'].apply(extract_model)
    plt.figure(figsize=(12, 6))
    df['model_group'].value_counts().plot(kind='bar')
    plt.title('Top Toyota Models in Dataset')
    plt.xlabel('Model')
    plt.ylabel('Count')
    plt.savefig('model_distribution.png')
    print("Saved model_distribution.png")
    
    # Summary stats
    print("\nSummary Statistics:")
    print(df[['price', 'year', 'mileage']].describe())

if __name__ == "__main__":
    perform_eda()
