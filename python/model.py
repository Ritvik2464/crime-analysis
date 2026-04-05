import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
import os

# ─── Load Data ────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "../data/sample_data.csv")
OUT  = os.path.join(BASE, "../data/outputs")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(DATA)
print("Data loaded:", df.shape)
print(df.head())

# ─── Feature Engineering ──────────────────────────────────────────────────────
# Encode state as number
df["state_code"] = df["state"].astype("category").cat.codes

# Features: year + state_code → predict total_ipc
X = df[["year", "state_code"]]
y = df["total_ipc"]

# ─── Standardize ──────────────────────────────────────────────────────────────
scaler   = StandardScaler()
X_scaled = scaler.fit_transform(X)
print("\nData standardized ✅")

# ─── Train Test Split ─────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)
print(f"Train: {len(X_train)} | Test: {len(X_test)}")

# ─── Linear Regression ───────────────────────────────────────────────────────
lr = LinearRegression()
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)

print("\n── Linear Regression ──")
print(f"  R² Score : {r2_score(y_test, y_pred_lr):.4f}")
print(f"  MAE      : {mean_absolute_error(y_test, y_pred_lr):.2f}")

# ─── Random Forest ───────────────────────────────────────────────────────────
rf = RandomForestRegressor(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)

print("\n── Random Forest ──")
print(f"  R² Score : {r2_score(y_test, y_pred_rf):.4f}")
print(f"  MAE      : {mean_absolute_error(y_test, y_pred_rf):.2f}")

# ─── Actual vs Predicted Plot ─────────────────────────────────────────────────
plt.figure(figsize=(8, 5))
plt.scatter(y_test, y_pred_lr, color="#1a56a0", label="Linear Regression",
            alpha=0.7, edgecolors="black", linewidth=0.5)
plt.scatter(y_test, y_pred_rf, color="#d63b3b", label="Random Forest",
            alpha=0.7, edgecolors="black", linewidth=0.5, marker="^")
min_val = min(y_test.min(), y_pred_lr.min())
max_val = max(y_test.max(), y_pred_lr.max())
plt.plot([min_val, max_val], [min_val, max_val], "k--", linewidth=1,
         label="Perfect Prediction")
plt.xlabel("Actual Total IPC Cases")
plt.ylabel("Predicted")
plt.title("Actual vs Predicted Crime Cases")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUT, "actual_vs_predicted.png"), dpi=150)
plt.close()
print("\nPrediction plot saved ✅")

# ─── Year-wise Trend Plot ─────────────────────────────────────────────────────
trend = df.groupby("year")["total_ipc"].sum().reset_index()

plt.figure(figsize=(10, 5))
plt.plot(trend["year"], trend["total_ipc"], color="#1a56a0",
         linewidth=2, marker="o", markersize=6)
plt.fill_between(trend["year"], trend["total_ipc"],
                 alpha=0.1, color="#1a56a0")
plt.xlabel("Year")
plt.ylabel("Total IPC Cases")
plt.title("Year-wise Total IPC Crime Trend (All States)")
plt.xticks(trend["year"])
plt.tight_layout()
plt.savefig(os.path.join(OUT, "trend_plot.png"), dpi=150)
plt.close()
print("Trend plot saved ✅")

# ─── Top 10 States Plot ───────────────────────────────────────────────────────
top10 = df.groupby("state")["total_ipc"].sum().nlargest(10).reset_index()

plt.figure(figsize=(9, 5))
bars = plt.barh(top10["state"], top10["total_ipc"], color="#1a56a0")
plt.xlabel("Total IPC Cases (2001-2012)")
plt.title("Top 10 States by Total IPC Crimes")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "top10_states.png"), dpi=150)
plt.close()
print("Top 10 states plot saved ✅")

# ─── Predict 2013 ────────────────────────────────────────────────────────────
print("\n── Predicting 2013 estimates ──")
states      = df["state"].unique()
state_codes = df[["state","state_code"]].drop_duplicates().set_index("state")

future = pd.DataFrame({
    "year"       : 2013,
    "state_code" : [state_codes.loc[s, "state_code"] for s in states],
    "state"      : states
})

X_future       = scaler.transform(future[["year","state_code"]])
predicted_2013 = rf.predict(X_future)

results = pd.DataFrame({
    "state"                  : states,
    "predicted_total_ipc_2013": predicted_2013.astype(int)
}).sort_values("predicted_total_ipc_2013", ascending=False)

print(results.to_string(index=False))
results.to_csv(os.path.join(OUT, "predictions_2013.csv"), index=False)
print("\nPredictions saved ✅")
print("\nAll done! Check data/outputs/ folder ✅")