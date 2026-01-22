import json
import pandas as pd

def format_llama3(row):
    # System prompt
    system_prompt = "You are a South African car valuation expert. Predict the fair market price of Toyota vehicles in South African Rand (ZAR) based on the provided description. Respond with the estimated price."
    
    # User input
    description = f"{int(row['year'])} {row['full_description']} with {int(row['mileage']):,} km"
    if pd.notna(row.get('location')) and row['location'] != 'Unknown':
        description += f" in {row['location']}"
    
    user_input = f"Predict the price for this vehicle: {description}"
    
    # Assistant output
    assistant_output = f"The estimated price is R {int(row['price']):,}"
    
    # Llama 3 Chat Format
    return {
        "instruction": system_prompt,
        "input": user_input,
        "output": assistant_output
    }

def prepare_data():
    print("📝 Formatting data for Llama 3...")
    
    train_df = pd.read_json('train_data.json')
    test_df = pd.read_json('test_data.json')
    
    train_llama = [format_llama3(row) for _, row in train_df.iterrows()]
    test_llama = [format_llama3(row) for _, row in test_df.iterrows()]
    
    with open('train_llama3.jsonl', 'w', encoding='utf-8') as f:
        for item in train_llama:
            f.write(json.dumps(item) + '\n')
            
    with open('test_llama3.jsonl', 'w', encoding='utf-8') as f:
        for item in test_llama:
            f.write(json.dumps(item) + '\n')
            
    print(f"✅ Prepared {len(train_llama)} training examples and {len(test_llama)} test examples.")

if __name__ == "__main__":
    prepare_data()
