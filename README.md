# 🚗 Toyota Price Predictor: A Multi-Model Comparison Study

This project explores the effectiveness of various machine learning and AI techniques in predicting the fair market price of Toyota vehicles in South Africa. We compare traditional statistical models, advanced NLP techniques, and state-of-the-art Large Language Models (LLMs).

## 📊 The Challenge
Predicting car prices in South Africa is complex due to the high impact of specific variants (e.g., "Legend 50", "GD-6", "Raider") which can change the price of the same base model by hundreds of thousands of Rands.

## 📈 Model Performance Comparison

| Rank | Model | R-Squared ($R^2$) | Mean Absolute Error (MAE) |
| :--- | :--- | :--- | :--- |
| 🥇 | **TF-IDF + Ridge Regression** | **0.9478** | **R 47,545** |
| 🥈 | **BoW + Linear Regression** | 0.9316 | R 56,487 |
| 🥉 | **XGBoost** | 0.8466 | R 81,131 |
| 4 | **Linear Regression** | 0.8311 | R 91,611 |
| 5 | **Random Forest** | 0.8193 | R 85,376 |
| 6 | **Llama 3.1 (Fine-Tuned)** | 0.7958 | R 108,758 |

## 💡 Key Findings
1. **The Power of Keywords**: The **TF-IDF Model** outperformed all others. By using N-grams (capturing phrases like "Single Cab" or "GD-6"), it was able to understand the specific value of high-end variants better than the LLM with limited training.
2. **AI vs. Statistics**: While Llama 3.1 is incredibly powerful, this study shows that for specific tabular/text hybrid data, traditional "shallow" learning models with smart feature engineering (like TF-IDF) can be more accurate and significantly cheaper to run.
3. **Fine-Tuning Potential**: The Llama 3.1 model achieved an $R^2$ of ~0.80 with only 60 steps of training. With more compute time (3-5 epochs), it is expected to surpass the statistical models by understanding the deeper semantic meaning of descriptions.

## 🛠️ Tech Stack
- **Data Acquisition**: Custom scrapers for `cars.co.za` and `autotrader.co.za`.
- **Data Processing**: Python, Pandas, Scikit-Learn.
- **AI/LLM**: Meta Llama 3.1, Unsloth, Hugging Face.
- **Evaluation**: R-Squared, MAE, RMSE.

## 🚀 How to Run
1. Clone the repo.
2. Install requirements: `pip install -r requirements.txt`.
3. Run the model scripts: `python3 model_2_advanced_nlp.py`.
4. For Llama 3.1 training, use the provided `Toyota_Llama3_FineTuning.ipynb` in Google Colab.

---
*Developed by George Tanaka - 2026*
