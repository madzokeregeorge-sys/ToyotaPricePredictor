import pandas as pd
from sklearn.model_selection import train_test_split
import os

def create_master_split(input_file="toyota_cleaned_master.json"):
    print("🎯 Creating Stratified Master Split...")
    df = pd.read_json(input_file)
    
    # Stratified split based on model_group
    train_df, test_df = train_test_split(
        df, 
        test_size=0.2, 
        random_state=42, 
        stratify=df['model_group']
    )
    
    train_df.to_json('train_data.json', orient='records', indent=2)
    test_df.to_json('test_data.json', orient='records', indent=2)
    
    print(f"✅ Master Split Created:")
    print(f"   Total: {len(df)}")
    print(f"   Training Set: {len(train_df)}")
    print(f"   Test Set: {len(test_df)}")
    
    # Show distribution to verify balance
    print("\n📊 Test Set Model Distribution:")
    print(test_df['model_group'].value_counts())

if __name__ == "__main__":
    create_master_split()
