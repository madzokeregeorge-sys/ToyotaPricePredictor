import pandas as pd
import numpy as np
import json
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def run_advanced_nlp_regression():
    print("🚀 Model 2.1: TF-IDF + Ridge Regression (Advanced NLP)")
    
    # 1. Load Data
    train_df = pd.read_json('train_data.json')
    test_df = pd.read_json('test_data.json')
    
    # 2. Define Features and Target
    X_train = train_df[['year', 'mileage', 'full_description']]
    y_train = train_df['price']
    X_test = test_df[['year', 'mileage', 'full_description']]
    y_test = test_df['price']
    
    # 3. Preprocessing Pipeline
    # Using TF-IDF instead of BoW to weigh unique keywords (like "Legend 50") higher
    # Using n-grams (1,2) to capture phrases like "GD-6" or "Single Cab"
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), ['year', 'mileage']),
            ('text', TfidfVectorizer(
                stop_words='english', 
                max_features=1000, 
                ngram_range=(1, 2)
            ), 'full_description')
        ])
    
    # 4. Create and Train Pipeline
    # Using Ridge Regression (L2 Regularization) to prevent overfitting on rare keywords
    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', Ridge(alpha=1.0))
    ])
    
    model.fit(X_train, y_train)
    
    # 5. Evaluate
    y_pred = model.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    print(f"\n📊 Official Results for Advanced NLP Model:")
    print(f"   R-Squared: {r2:.4f}")
    print(f"   Mean Absolute Error (MAE): R {mae:,.2f}")
    print(f"   Root Mean Squared Error (RMSE): R {rmse:,.2f}")
    
    # 6. Save results
    results = {"model_name": "TF-IDF + Ridge (Advanced NLP)", "r2": r2, "mae": mae, "rmse": rmse}
    with open('model_2_advanced_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n✅ Advanced NLP Model complete. Results saved.")

if __name__ == "__main__":
    run_advanced_nlp_regression()
