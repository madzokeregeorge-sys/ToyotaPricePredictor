import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
import os

def thorough_eda(input_file="toyota_master_dataset.json"):
    print("🔍 Starting Thorough EDA...")
    
    if not os.path.exists(input_file):
        print(f"❌ Error: {input_file} not found.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    
    # 1. Basic Info & Missing Values
    print("\n--- Basic Information ---")
    print(df.info())
    print("\n--- Missing Values ---")
    print(df.isnull().sum())
    
    # 2. Model Extraction (Refined)
    def extract_model(title):
        title = str(title).lower()
        models = [
            'hilux', 'fortuner', 'corolla', 'starlet', 'urban cruiser', 
            'rav4', 'land cruiser', 'prado', 'quantum', 'vitz', 
            'etios', 'avanza', 'rush', 'rumion', 'agya', 'yaris', 
            'camry', 'c-hr', 'cross'
        ]
        for m in models:
            if m in title:
                if m == 'cross' or m == 'corolla':
                    if 'cross' in title: return 'Corolla Cross'
                    return 'Corolla'
                return m.title()
        return 'Other'

    df['model_group'] = df['title'].apply(extract_model)
    
    # 3. Model Distribution (Balance Check)
    plt.figure(figsize=(12, 6))
    model_counts = df['model_group'].value_counts()
    sns.barplot(x=model_counts.index, y=model_counts.values, palette='viridis')
    plt.title('Distribution of Toyota Models (Balance Check)')
    plt.xticks(rotation=45)
    plt.ylabel('Count')
    plt.savefig('eda_model_distribution.png')
    print("\n--- Model Distribution ---")
    print(model_counts)
    
    # 4. Price Analysis by Model
    plt.figure(figsize=(14, 7))
    sns.boxplot(x='model_group', y='price', data=df)
    plt.title('Price Range by Model')
    plt.xticks(rotation=45)
    plt.ylabel('Price (ZAR)')
    plt.savefig('eda_price_by_model.png')
    
    # 5. Year Distribution
    plt.figure(figsize=(10, 6))
    sns.countplot(x='year', data=df, palette='magma')
    plt.title('Year Distribution')
    plt.savefig('eda_year_distribution.png')
    
    # 6. Correlation Heatmap
    plt.figure(figsize=(8, 6))
    correlation = df[['price', 'year', 'mileage']].corr()
    sns.heatmap(correlation, annot=True, cmap='coolwarm', fmt=".2f")
    plt.title('Correlation Heatmap (Price, Year, Mileage)')
    plt.savefig('eda_correlation_heatmap.png')
    
    # 7. Outlier Detection (Price vs Mileage)
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='mileage', y='price', hue='model_group', data=df, alpha=0.5)
    plt.title('Price vs Mileage (Outlier Detection)')
    plt.savefig('eda_price_vs_mileage_scatter.png')
    
    # 8. Summary Statistics
    print("\n--- Summary Statistics ---")
    print(df[['price', 'year', 'mileage']].describe())
    
    print("\n✅ Thorough EDA Complete!")
    print("📈 Plots saved: eda_model_distribution.png, eda_price_by_model.png, eda_year_distribution.png, eda_correlation_heatmap.png, eda_price_vs_mileage_scatter.png")

if __name__ == "__main__":
    import sys
    input_file = sys.argv[1] if len(sys.argv) > 1 else "toyota_master_dataset.json"
    thorough_eda(input_file)
