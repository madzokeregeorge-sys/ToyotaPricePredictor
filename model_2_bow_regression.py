import pandas as pd
import numpy as np
import json
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def run_bow_regression():
    print("🚀 Model 2: Bag of Words + Linear Regression (Official Split)")
    
    # 1. Load Data
    train_df = pd.read_json('train_data.json')
    test_df = pd.read_json('test_data.json')
    
    # 2. Define Features and Target
    X_train = train_df[['year', 'mileage', 'full_description']]
    y_train = train_df['price']
    X_test = test_df[['year', 'mileage', 'full_description']]
    y_test = test_df['price']
    
    # 3. Preprocessing Pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), ['year', 'mileage']),
            ('text', CountVectorizer(stop_words='english', max_features=500), 'full_description')
        ])
    
    # 4. Create and Train Pipeline
    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', LinearRegression())
    ])
    
    model.fit(X_train, y_train)
    
    # 5. Evaluate
    y_pred = model.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    print(f"\n📊 Official Results for Model 2:")
    print(f"   R-Squared: {r2:.4f}")
    print(f"   Mean Absolute Error (MAE): R {mae:,.2f}")
    print(f"   Root Mean Squared Error (RMSE): R {rmse:,.2f}")
    
    # 6. Save results
    results = {"model_name": "BoW + Linear Regression", "r2": r2, "mae": mae, "rmse": rmse}
    with open('model_2_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Save predictions
    test_df_pred = test_df.copy()
    test_df_pred['predicted_price'] = y_pred
    test_df_pred.to_csv('model_2_predictions.csv', index=False)

if __name__ == "__main__":
    run_bow_regression()
