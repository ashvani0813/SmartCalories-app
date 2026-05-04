import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

import matplotlib.pyplot as plt

# =========================
# LOAD DATA
# =========================
df = pd.read_csv("calories.csv")

# Drop unnecessary column
df = df.drop(columns=["User_ID"], errors="ignore")

# Encode categorical variable
le = LabelEncoder()
df["Gender"] = le.fit_transform(df["Gender"])

# =========================
# EDA 
# =========================

print("\nDataset Info:")
print(df.info())

print("\nStatistical Summary:")
print(df.describe())

# Correlation Heatmap (simple version)
corr = df.corr()

plt.figure()
plt.imshow(corr)
plt.title("Correlation Matrix")
plt.colorbar()
plt.show()

# =========================
# SPLIT DATA
# =========================
X = df.drop("Calories", axis=1)
y = df["Calories"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# =========================
#  FEATURE SCALING
# =========================
scaler = StandardScaler()

X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# =========================
#  DEFINE MODELS
# =========================
models = {
    "Linear Regression": LinearRegression(),
    "Decision Tree": DecisionTreeRegressor(),
    "Random Forest": RandomForestRegressor(n_estimators=100),
    "SVR": SVR(),
    "Gradient Boosting": GradientBoostingRegressor()
}

results = {}

# =========================
#  TRAIN & EVALUATE
# =========================
for name, model in models.items():
    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, pred)
    mse = mean_squared_error(y_test, pred)
    r2 = r2_score(y_test, pred)

    results[name] = {
        "MAE": mae,
        "MSE": mse,
        "R2": r2
    }

    print(f"{name} Results:")
    print(f"MAE: {mae}")
    print(f"MSE: {mse}")
    print(f"R2: {r2}")

# =========================
#  BEST MODEL
# =========================
results_df = pd.DataFrame(results).T

best_model_name = results_df["R2"].idxmax()
print("\nBest Model:", best_model_name)
print(results_df.sort_values(by="R2", ascending=False))

# =========================
# VISUALIZATION 
# =========================
best_model = models[best_model_name]
pred = best_model.predict(X_test)

# Actual vs Predicted
plt.figure()
plt.scatter(y_test, pred)
plt.xlabel("Actual")
plt.ylabel("Predicted")
plt.title(f"{best_model_name} - Actual vs Predicted")
plt.show()

# Residuals
plt.figure()
plt.scatter(pred, y_test - pred)
plt.xlabel("Predicted")
plt.ylabel("Error")
plt.title("Residual Plot")
plt.show()

# Error distribution
plt.figure()
plt.hist(y_test - pred, bins=20)
plt.title("Error Distribution")
plt.show()
import streamlit as st
import joblib
import os

st.title("Debug Mode")

st.write("Files in folder:", os.listdir())

try:
    model = joblib.load("best_model.pkl")
    scaler = joblib.load("scaler.pkl")
    st.success("Model Loaded Successfully ✅")
except Exception as e:
    st.error(f"Error: {e}")