import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib

print("Loading dataset...")

data = pd.read_csv("dataset.csv")

print(data.head())

X = data.drop("hypertension", axis=1)
y = data["hypertension"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier()

print("Training model...")

model.fit(X_train, y_train)

joblib.dump(model, "hypertension_model.pkl")

print("Model saved successfully")