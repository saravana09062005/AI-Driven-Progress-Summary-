# backend/model_training.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

# Load data
data_path = os.path.join(os.path.dirname(__file__), "data.csv")
df = pd.read_csv(data_path)

# Encode categorical columns
le = LabelEncoder()
df["Activity_Level"] = le.fit_transform(df["Activity_Level"])  # target variable

# Split data
X = df[["Hours_Studied", "Tasks_Completed", "Breaks_Taken"]]  # features
y = df["Activity_Level"]  # label

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Save model and label encoder
joblib.dump(model, os.path.join(os.path.dirname(__file__), "productivity_model.pkl"))
joblib.dump(le, os.path.join(os.path.dirname(__file__), "label_encoder.pkl"))

print("✅ Model trained and saved successfully!")
