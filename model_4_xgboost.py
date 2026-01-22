import pandas as pd
import numpy as np
import json
from xgboost import XGBRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import LabelEncoder

def run_xgboost():
    print("🚀 Model 4: XGBoost (Official Split)")
    
    # 1. Load Data
    train_df = pd.read_json('train_data.json')
    test_df = pd.read_json('test_data.json')
    
    # 2. Define Features and Target
    X_train = train_df[['year', 'mileage', 'model_group']].copy()
    y_train = train_df['price']
    X_test = test_df[['year', 'mileage', 'model_group']].copy()
    y_test = test_df['price']
    
    # 3. Label Encode categorical data
    le = LabelEncoder()
    # Fit on all possible labels to avoid errors
    all_models = pd.concat([train_df['model_group'], test_df['model_group']])
    le.fit(all_models)
    
    X_train['model_group'] = le.transform(X_train['model_group'])
    X_test['model_group'] = le.transform(X_test['model_group'])
    
    # 4. Create and Train Model
    model = XGBRegressor(n_estimators=100, learning_rate=0.1, max_depth=6, random_state=42)
    model.fit(X_train, y_train)
    
    # 5. Evaluate
    y_pred = model.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    print(f"\n📊 Official Results for Model 4:")
    print(f"   R-Squared: {r2:.4f}")
    print(f"   Mean Absolute Error (MAE): R {mae:,.2f}")
    print(f"   Root Mean Squared Error (RMSE): R {rmse:,.2f}")
    
    # 6. Save results
    results = {"model_name": "XGBoost", "r2": r2, "mae": mae, "rmse": rmse}
    with open('model_4_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Save predictions
    test_df_pred = test_df.copy()
    test_df_pred['predicted_price'] = y_pred
    test_df_pred.to_csv('model_4_predictions.csv', index=False)

if __name__ == "__main__":
    run_xgboost()
