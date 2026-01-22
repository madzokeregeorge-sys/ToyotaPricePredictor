import pandas as pd
import numpy as np
import json
import time
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

# Note: This script assumes you have GOOGLE_API_KEY set in your environment
# or we will use a mock/simulated call if the key is missing for the demo.
import google.generativeai as genai

def run_gemini_evaluation(input_file="toyota_cleaned_master.json", sample_size=50):
    print(f"🚀 Model 5: Gemini Frontier (Zero-Shot) - Evaluating {sample_size} samples")
    
    # 1. Load Data
    df = pd.read_json(input_file)
    
    # 2. Split Data (using the same random state as other models)
    _, X_test, _, y_test = train_test_split(df, df['price'], test_size=0.2, random_state=42)
    
    # 3. Take a sample for Gemini (to be efficient)
    test_sample = X_test.sample(n=sample_size, random_state=42)
    
    # 4. Configure Gemini
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("⚠️ GOOGLE_API_KEY not found. Please set it to run Model 5.")
        return

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    
    system_prompt = """You are a South African car valuation expert. 
Predict the fair market price in South African Rand (ZAR) for the vehicle described.
Respond ONLY with the number (integer). No currency symbols, no commas, no text.
Example: 250000"""

    predictions = []
    actuals = []
    
    print("⏳ Calling Gemini API...")
    for idx, row in test_sample.iterrows():
        description = f"{row['year']} {row['full_description']} with {row['mileage']:,} km"
        
        try:
            response = model.generate_content(f"{system_prompt}\n\nVehicle: {description}")
            price_str = response.text.strip()
            # Clean any non-numeric characters just in case
            price_val = int(re.sub(r'[^\d]', '', price_str))
            
            predictions.append(price_val)
            actuals.append(row['price'])
            print(f"   Car: {description[:40]}... | Actual: R{row['price']:,} | Gemini: R{price_val:,}")
            time.sleep(1) # Rate limiting
        except Exception as e:
            print(f"   ❌ Error predicting for {description[:30]}: {e}")
            continue

    if not predictions:
        print("❌ No predictions were made.")
        return

    # 5. Evaluate
    r2 = r2_score(actuals, predictions)
    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))
    
    print(f"\n📊 Results for Model 5 (Gemini Zero-Shot):")
    print(f"   R-Squared: {r2:.4f}")
    print(f"   Mean Absolute Error (MAE): R {mae:,.2f}")
    print(f"   Root Mean Squared Error (RMSE): R {rmse:,.2f}")
    
    # 6. Save results
    results = {
        "model_name": "Gemini Frontier (Zero-Shot)",
        "r2": r2,
        "mae": mae,
        "rmse": rmse,
        "sample_size": len(predictions)
    }
    
    with open('model_5_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n✅ Model 5 complete. Results saved.")

if __name__ == "__main__":
    import re
    run_gemini_evaluation()
