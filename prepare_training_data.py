"""
Data Preparation Script for Llama 3 Fine-tuning
Converts scraped car data into training format
"""

import json
import random


def create_training_prompt(car):
    """Create a training prompt from car data"""
    # Build description from available fields
    parts = []
    
    if car.get('year'):
        parts.append(f"{car['year']}")
    
    if car.get('title'):
        parts.append(car['title'])
    
    if car.get('mileage'):
        parts.append(f"{car['mileage']:,} km")
    
    if car.get('location'):
        parts.append(f"Location: {car['location']}")
    
    description = " ".join(parts)
    
    return description


def prepare_for_llama3(input_file='toyota_cars_data.json', output_file='llama3_training_data.jsonl'):
    """
    Convert scraped data to Llama 3 training format (JSONL)
    Each line is a JSON object with 'instruction', 'input', and 'output' fields
    """
    
    # Load scraped data
    with open(input_file, 'r', encoding='utf-8') as f:
        cars_data = json.load(f)
    
    # Filter cars with both description and price
    valid_cars = [
        car for car in cars_data 
        if car.get('price') and (car.get('title') or car.get('year'))
    ]
    
    print(f"Loaded {len(cars_data)} cars, {len(valid_cars)} have valid data for training")
    
    # Create training examples
    training_examples = []
    
    for car in valid_cars:
        description = create_training_prompt(car)
        price = car['price']
        
        # Create multiple prompt variations for better training
        prompts = [
            f"Predict the price for this Toyota: {description}",
            f"What is the estimated price of: {description}",
            f"How much would this car cost: {description}",
            f"Estimate the value of: {description}",
            f"Price prediction for: {description}"
        ]
        
        # Use one random prompt per car
        selected_prompt = random.choice(prompts)
        
        example = {
            "instruction": "You are a car price prediction expert. Predict the price of Toyota cars based on their description.",
            "input": selected_prompt,
            "output": f"R {price:,}"
        }
        
        training_examples.append(example)
    
    # Save as JSONL (one JSON object per line)
    with open(output_file, 'w', encoding='utf-8') as f:
        for example in training_examples:
            f.write(json.dumps(example, ensure_ascii=False) + '\n')
    
    print(f"\n✓ Created {len(training_examples)} training examples")
    print(f"✓ Saved to {output_file}")
    
    # Print sample
    print("\n" + "="*60)
    print("Sample Training Example:")
    print("="*60)
    sample = training_examples[0]
    print(f"Instruction: {sample['instruction']}")
    print(f"Input: {sample['input']}")
    print(f"Output: {sample['output']}")
    print("="*60)
    
    return training_examples


def create_alpaca_format(input_file='toyota_cars_data.json', output_file='alpaca_format.json'):
    """
    Create Alpaca-style training format
    """
    with open(input_file, 'r', encoding='utf-8') as f:
        cars_data = json.load(f)
    
    valid_cars = [
        car for car in cars_data 
        if car.get('price') and (car.get('title') or car.get('year'))
    ]
    
    alpaca_data = []
    
    for car in valid_cars:
        description = create_training_prompt(car)
        price = car['price']
        
        entry = {
            "instruction": "Predict the price of this Toyota car.",
            "input": description,
            "output": f"The estimated price is R {price:,}"
        }
        
        alpaca_data.append(entry)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(alpaca_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Created Alpaca format with {len(alpaca_data)} examples")
    print(f"✓ Saved to {output_file}")


def main():
    """Main function"""
    print("="*60)
    print("Llama 3 Training Data Preparation")
    print("="*60)
    
    # Check if data file exists
    import os
    if not os.path.exists('toyota_cars_data.json'):
        print("\n❌ Error: toyota_cars_data.json not found")
        print("Please run the scraper first to collect data")
        return
    
    # Create both formats
    prepare_for_llama3()
    create_alpaca_format()
    
    print("\n✓ Data preparation complete!")
    print("\nYou can now use these files for fine-tuning:")
    print("  - llama3_training_data.jsonl (JSONL format)")
    print("  - alpaca_format.json (Alpaca format)")


if __name__ == "__main__":
    main()
