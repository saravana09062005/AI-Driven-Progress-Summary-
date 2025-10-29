import pandas as pd
import joblib

def predict_weekly_productivity(input_csv="data.csv"):
    model = joblib.load("productivity_model.pkl")
    df = pd.read_csv(input_csv)
    X = df[['tasks_completed', 'hours_spent', 'bugs_fixed', 'learning_time']]
    df['predicted_productivity'] = model.predict(X)
    return df[['day', 'predicted_productivity']]

if __name__ == "__main__":
    results = predict_weekly_productivity()
    print(results)
