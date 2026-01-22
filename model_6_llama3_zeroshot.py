import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import json
import pandas as pd
import re
from tqdm import tqdm
import numpy as np
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

def run_llama3_zeroshot(sample_size=100):
    print(f"🚀 Model 6: Llama 3 Zero-Shot (Evaluating {sample_size} samples)")
    
    model_id = "meta-llama/Llama-3.1-8B-Instruct"
    
    # 1. Load Data
    with open('test_llama3.jsonl', 'r') as f:
        test_data = [json.loads(line) for line in f]
    
    # Stratified sample (simple version: take every Nth)
    step = len(test_data) // sample_size
    test_sample = test_data[::step][:sample_size]
    
    # 2. Load Model
    print("⏳ Loading Llama 3 (this may take a while)...")
    tokenizer = AutoTokenizer.from_pretrained(model_id, token=True)
    
    # Use MPS for Mac if available, else CPU
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"Using device: {device}")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float16,
        device_map=device,
        token=True
    )
    
    predictions = []
    actuals = []
    
    print("⏳ Running predictions...")
    for item in tqdm(test_sample):
        prompt = f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{item['instruction']}<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n{item['input']}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"
        
        inputs = tokenizer(prompt, return_tensors="pt").to(device)
        
        with torch.no_grad():
            outputs = model.generate(**inputs, max_new_tokens=20, pad_token_id=tokenizer.eos_token_id)
            
        response = tokenizer.decode(outputs[0][inputs['input_ids'].shape[-1]:], skip_special_tokens=True)
        
        # Extract price from response
        price_match = re.search(r'R\s*([\d\s,]+)', response)
        if price_match:
            price_val = int(re.sub(r'[^\d]', '', price_match.group(1)))
            predictions.append(price_val)
            
            # Extract actual price from item['output']
            actual_match = re.search(r'R\s*([\d\s,]+)', item['output'])
            actual_val = int(re.sub(r'[^\d]', '', actual_match.group(1)))
            actuals.append(actual_val)
            
    if not predictions:
        print("❌ No valid predictions extracted.")
        return

    # 3. Evaluate
    r2 = r2_score(actuals, predictions)
    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))
    
    print(f"\n📊 Results for Llama 3 Zero-Shot:")
    print(f"   R-Squared: {r2:.4f}")
    print(f"   Mean Absolute Error (MAE): R {mae:,.2f}")
    print(f"   Root Mean Squared Error (RMSE): R {rmse:,.2f}")
    
    # 4. Save results
    results = {
        "model_name": "Llama 3 Zero-Shot",
        "r2": r2,
        "mae": mae,
        "rmse": rmse,
        "sample_size": len(predictions)
    }
    
    with open('model_6_zeroshot_results.json', 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    run_llama3_zeroshot(sample_size=20)
