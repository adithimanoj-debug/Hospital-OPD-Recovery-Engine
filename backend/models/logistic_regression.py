
# ============================================================
# HOSPITAL OPD NO-SHOW RECOVERY ENGINE
# NUMPY-BASED LOGISTIC REGRESSION
# ============================================================

import numpy as np
import pandas as pd
import json

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "backend" / "data" / "cleaned_appointments.csv"
MODEL_DIR = PROJECT_ROOT / "backend" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("\n========== LOGISTIC REGRESSION TRAINING ==========\n")

# 1. LOAD DATA
df = pd.read_csv(DATA_PATH)

# 2. SELECT FEATURES
features = [
    "Age",
    "Gender_Encoded",
    "Scholarship",
    "Hipertension",
    "Diabetes",
    "Alcoholism",
    "Handcap",
    "Lead_Time",
    "Appointment_Weekday",
    "Appointment_Month",
    "Appointment_Day",
    "Scheduled_Weekday"
]

X = df[features].to_numpy(dtype=np.float64)
y = df["No_Show_Target"].to_numpy(dtype=np.float64)

# 3. TRAIN/TEST SPLIT
rng = np.random.default_rng(42)

indices = rng.permutation(len(X))

split = int(len(X) * 0.80)

train_idx = indices[:split]
test_idx = indices[split:]

X_train = X[train_idx]
X_test = X[test_idx]

y_train = y[train_idx]
y_test = y[test_idx]

# 4. STANDARDIZE FEATURES
mean = X_train.mean(axis=0)
std = X_train.std(axis=0)

std[std == 0] = 1

X_train = (X_train - mean) / std
X_test = (X_test - mean) / std

# Add intercept
X_train = np.column_stack([
    np.ones(len(X_train)), X_train
])

X_test = np.column_stack([
    np.ones(len(X_test)), X_test
])

# 5. LOGISTIC REGRESSION
weights = np.zeros(X_train.shape[1])

learning_rate = 0.05
epochs = 500

# Class-balanced sample weights
positive_weight = len(y_train) / (2 * max(y_train.sum(), 1))
negative_weight = len(y_train) / (2 * max((1-y_train).sum(), 1))

sample_weights = np.where(
    y_train == 1,
    positive_weight,
    negative_weight
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Training Logistic Regression...")

for epoch in range(epochs):

    scores = np.clip(X_train @ weights, -30, 30)

    probabilities = 1 / (1 + np.exp(-scores))

    errors = (probabilities - y_train) * sample_weights

    gradient = (X_train.T @ errors) / len(y_train)

    weights -= learning_rate * gradient

    if (epoch + 1) % 100 == 0:
        print("Completed epoch:", epoch + 1)

# 6. PREDICTIONS
test_scores = np.clip(X_test @ weights, -30, 30)

test_probabilities = 1 / (1 + np.exp(-test_scores))

predictions = (test_probabilities >= 0.5).astype(int)

# 7. EVALUATION METRICS
actual = y_test.astype(int)

tp = np.sum((actual == 1) & (predictions == 1))
tn = np.sum((actual == 0) & (predictions == 0))
fp = np.sum((actual == 0) & (predictions == 1))
fn = np.sum((actual == 1) & (predictions == 0))

accuracy = (tp + tn) / len(actual)
precision = tp / max(tp + fp, 1)
recall = tp / max(tp + fn, 1)

f1 = (
    2 * precision * recall /
    max(precision + recall, 1e-12)
)

# Calculate ROC-AUC using ranks
order = np.argsort(test_probabilities)
ranks = np.empty(len(order), dtype=float)
ranks[order] = np.arange(1, len(order) + 1)

positive_count = np.sum(actual == 1)
negative_count = np.sum(actual == 0)

auc = (
    ranks[actual == 1].sum()
    - positive_count * (positive_count + 1) / 2
) / max(positive_count * negative_count, 1)

# 8. DISPLAY RESULTS
metrics = {
    "accuracy": round(float(accuracy), 4),
    "precision": round(float(precision), 4),
    "recall": round(float(recall), 4),
    "f1_score": round(float(f1), 4),
    "roc_auc": round(float(auc), 4)
}

print("\n========== MODEL RESULTS ==========")

for name, value in metrics.items():
    print(name.upper(), ":", value)

print("\nConfusion Matrix:")
print([[tn, fp], [fn, tp]])

# 9. SAVE MODEL PARAMETERS
model_data = {
    "algorithm": "NumPy Logistic Regression",
    "features": features,
    "weights": weights.tolist(),
    "mean": mean.tolist(),
    "std": std.tolist(),
    "threshold": 0.5
}

with open(MODEL_DIR / "logistic_model.json", "w") as file:
    json.dump(model_data, file, indent=4)

with open(MODEL_DIR / "logistic_metrics.json", "w") as file:
    json.dump(metrics, file, indent=4)

print("\nModel saved successfully!")
print("Location:", MODEL_DIR / "logistic_model.json")

print("\nLOGISTIC REGRESSION COMPLETED!")
