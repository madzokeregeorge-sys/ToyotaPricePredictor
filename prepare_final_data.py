import json
import pandas as pd
import random

def prepare_final_training_data(input_file="toyota_cleaned_master.json", output_file="toyota_training_final.jsonl"):
    print(f"🤖 Preparing final training data from {input_file}...")
    
    df = pd.read_json(input_file)
    
    training_examples = []
    
    for _, row in df.iterrows():
        # Create a rich description
        description = f"{int(row['year'])} {row['title']} with {int(row['mileage']):,} km"
        if pd.notna(row.get('location')) and row['location'] != 'Unknown':
            description += f" in {row['location']}"
            
        # Instruction variations
        instructions = [
            "Predict the fair market price for this Toyota vehicle in South Africa.",
            "What is the estimated value of this Toyota car?",
            "As a car valuation expert, provide a price estimate for this vehicle.",
            "Estimate the selling price for the following Toyota model in the SA market."
        ]
        
        example = {
            "instruction": random.choice(instructions),
            "input": description,
            "output": f"The estimated price is R {int(row['price']):,}"
        }
        training_examples.append(example)
    
    # Shuffle
    random.shuffle(training_examples)
    
    # Save as JSONL
    with open(output_file, 'w', encoding='utf-8') as f:
        for ex in training_examples:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
            
    print(f"✅ Created {len(training_examples)} training examples in {output_file}")

if __name__ == "__main__":
    prepare_final_training_data()
