
# ============================================================
# HOSPITAL OPD QUEUE & NO-SHOW RECOVERY ENGINE
# STEP 20: RANDOM FOREST USING PURE PYTHON
# ============================================================

import numpy as np
import pandas as pd
import json

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "backend" / "data" / "cleaned_appointments.csv"
MODEL_PATH = ROOT / "backend" / "models" / "random_forest_model.json"

print("\n========== RANDOM FOREST TRAINING ==========\n")

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

df = pd.read_csv(DATA_PATH)

numeric_features = [
    "Age", "Gender_Encoded", "Scholarship",
    "Hipertension", "Diabetes", "Alcoholism",
    "Handcap", "Lead_Time", "Appointment_Weekday",
    "Appointment_Month", "Appointment_Day",
    "Scheduled_Weekday"
]

X_df = df[numeric_features + ["Neighbourhood"]].copy()

X_df = pd.get_dummies(
    X_df,
    columns=["Neighbourhood"],
    dtype=float
)

X = X_df.to_numpy(dtype=np.float64)
y = df["No_Show_Target"].to_numpy(dtype=int)

feature_names = X_df.columns.tolist()

# ------------------------------------------------------------
# 2. STRATIFIED TRAIN TEST SPLIT
# ------------------------------------------------------------

rng = np.random.default_rng(42)

class_0 = np.where(y == 0)[0]
class_1 = np.where(y == 1)[0]

rng.shuffle(class_0)
rng.shuffle(class_1)

split_0 = int(len(class_0) * 0.8)
split_1 = int(len(class_1) * 0.8)

train_idx = np.concatenate([
    class_0[:split_0],
    class_1[:split_1]
])

test_idx = np.concatenate([
    class_0[split_0:],
    class_1[split_1:]
])

rng.shuffle(train_idx)
rng.shuffle(test_idx)

X_train, X_test = X[train_idx], X[test_idx]
y_train, y_test = y[train_idx], y[test_idx]

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Features:", X.shape[1])

# ------------------------------------------------------------
# 3. DECISION TREE IMPLEMENTATION
# ------------------------------------------------------------

class DecisionTree:

    def __init__(
        self,
        max_depth=8,
        min_samples_split=100,
        max_features=5,
        max_thresholds=8
    ):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.max_features = max_features
        self.max_thresholds = max_thresholds
        self.tree = None

    def gini(self, y):

        if len(y) == 0:
            return 0

        _, counts = np.unique(
            y,
            return_counts=True
        )

        probabilities = counts / len(y)

        return 1 - np.sum(probabilities ** 2)

    def best_split(self, X, y):

        n_samples, n_features = X.shape

        features = rng.choice(
            n_features,
            size=min(self.max_features, n_features),
            replace=False
        )

        best_gain = 0
        best_split = None

        parent_gini = self.gini(y)

        for feature in features:

            values = np.unique(X[:, feature])

            if len(values) < 2:
                continue

            if len(values) > self.max_thresholds:
                thresholds = np.quantile(
                    values,
                    np.linspace(
                        0.1, 0.9,
                        self.max_thresholds
                    )
                )
            else:
                thresholds = (
                    values[:-1] + values[1:]
                ) / 2

            for threshold in thresholds:

                left_mask = X[:, feature] <= threshold
                right_mask = ~left_mask

                if (
                    left_mask.sum() == 0
                    or right_mask.sum() == 0
                ):
                    continue

                left_y = y[left_mask]
                right_y = y[right_mask]

                weighted_gini = (
                    len(left_y) / n_samples
                    * self.gini(left_y)
                    +
                    len(right_y) / n_samples
                    * self.gini(right_y)
                )

                gain = parent_gini - weighted_gini

                if gain > best_gain:

                    best_gain = gain

                    best_split = (
                        feature,
                        threshold,
                        left_mask
                    )

        return best_split

    def build_tree(self, X, y, depth=0):

        counts = np.bincount(y, minlength=2)

        probability = (
            counts[1] / len(y)
            if len(y) else 0
        )

        node = {
            "probability": float(probability),
            "samples": int(len(y))
        }

        if (
            depth >= self.max_depth
            or len(y) < self.min_samples_split
            or len(np.unique(y)) == 1
        ):
            return node

        split = self.best_split(X, y)

        if split is None:
            return node

        feature, threshold, left_mask = split

        node["feature"] = int(feature)
        node["threshold"] = float(threshold)

        node["left"] = self.build_tree(
            X[left_mask],
            y[left_mask],
            depth + 1
        )

        node["right"] = self.build_tree(
            X[~left_mask],
            y[~left_mask],
            depth + 1
        )

        return node

    def fit(self, X, y):

        self.tree = self.build_tree(X, y)

        return self

    def predict_one(self, row):

        node = self.tree

        while "feature" in node:

            feature = node["feature"]
            threshold = node["threshold"]

            if row[feature] <= threshold:
                node = node["left"]
            else:
                node = node["right"]

        return node["probability"]


# ------------------------------------------------------------
# 4. RANDOM FOREST IMPLEMENTATION
# ------------------------------------------------------------

class RandomForest:

    def __init__(self, n_estimators=15):

        self.n_estimators = n_estimators
        self.trees = []

    def fit(self, X, y):

        self.trees = []

        for i in range(self.n_estimators):

            print(
                f"Training tree {i + 1}/{self.n_estimators}"
            )

            indices = rng.choice(
                len(X),
                size=len(X),
                replace=True
            )

            tree = DecisionTree(
                max_depth=8,
                min_samples_split=100,
                max_features=max(1, int(np.sqrt(X.shape[1])))
            )

            tree.fit(
                X[indices],
                y[indices]
            )

            self.trees.append(tree)

        return self

    def predict_proba(self, X):

        probabilities = []

        for tree in self.trees:

            predictions = np.array([
                tree.predict_one(row)
                for row in X
            ])

            probabilities.append(predictions)

        return np.mean(
            probabilities,
            axis=0
        )


# ------------------------------------------------------------
# 5. TRAIN RANDOM FOREST
# ------------------------------------------------------------

forest = RandomForest(n_estimators=15)

forest.fit(X_train, y_train)

print("\nRandom Forest training completed!")

# ------------------------------------------------------------
# 6. PREDICTIONS
# ------------------------------------------------------------

probabilities = forest.predict_proba(X_test)

predictions = (
    probabilities >= 0.5
).astype(int)

# ------------------------------------------------------------
# 7. EVALUATION
# ------------------------------------------------------------

TP = np.sum((predictions == 1) & (y_test == 1))
TN = np.sum((predictions == 0) & (y_test == 0))
FP = np.sum((predictions == 1) & (y_test == 0))
FN = np.sum((predictions == 0) & (y_test == 1))

accuracy = (TP + TN) / len(y_test)
precision = TP / max(TP + FP, 1)
recall = TP / max(TP + FN, 1)

f1 = (
    2 * precision * recall /
    max(precision + recall, 1e-10)
)

def calculate_auc(actual, scores):

    order = np.argsort(scores)
    sorted_scores = scores[order]
    sorted_actual = actual[order]

    ranks = np.empty(len(actual), dtype=float)

    i = 0

    while i < len(actual):

        j = i + 1

        while (
            j < len(actual)
            and sorted_scores[j] == sorted_scores[i]
        ):
            j += 1

        ranks[order[i:j]] = (i + 1 + j) / 2
        i = j

    positive = actual == 1
    n_pos = positive.sum()
    n_neg = len(actual) - n_pos

    if n_pos == 0 or n_neg == 0:
        return float("nan")

    return (
        ranks[positive].sum()
        - n_pos * (n_pos + 1) / 2
    ) / (n_pos * n_neg)


auc = calculate_auc(y_test, probabilities)

print("\n========== RANDOM FOREST RESULTS ==========")

print(f"Accuracy : {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall   : {recall:.4f}")
print(f"F1 Score : {f1:.4f}")
print(f"ROC-AUC  : {auc:.4f}")

print("\nConfusion Matrix:")
print([[TN, FP], [FN, TP]])

# ------------------------------------------------------------
# 8. FEATURE IMPORTANCE
# ------------------------------------------------------------

# Permutation importance on a validation sample.
# This avoids relying on impurity-based importance.

baseline_predictions = probabilities >= 0.5

importance = []

sample_size = min(3000, len(X_test))
sample_indices = np.arange(sample_size)

baseline_f1 = (
    2 * np.sum(baseline_predictions[:sample_size] & (y_test[:sample_size] == 1))
    / max(
        2 * np.sum(baseline_predictions[:sample_size] & (y_test[:sample_size] == 1))
        + np.sum(baseline_predictions[:sample_size] & (y_test[:sample_size] == 0))
        + np.sum((~baseline_predictions[:sample_size]) & (y_test[:sample_size] == 1)),
        1
    )
)

for feature_index, feature_name in enumerate(feature_names):

    shuffled_X = X_test[:sample_size].copy()

    rng.shuffle(shuffled_X[:, feature_index])

    shuffled_probs = forest.predict_proba(shuffled_X)
    shuffled_pred = shuffled_probs >= 0.5

    tp = np.sum(shuffled_pred & (y_test[:sample_size] == 1))
    fp = np.sum(shuffled_pred & (y_test[:sample_size] == 0))
    fn = np.sum((~shuffled_pred) & (y_test[:sample_size] == 1))

    shuffled_f1 = 2 * tp / max(2 * tp + fp + fn, 1)

    importance.append({
        "feature": feature_name,
        "importance": float(max(0, baseline_f1 - shuffled_f1))
    })

importance.sort(
    key=lambda item: item["importance"],
    reverse=True
)

print("\nTop 10 features:")

for item in importance[:10]:
    print(item["feature"], round(item["importance"], 5))

# ------------------------------------------------------------
# 9. SAVE PORTABLE MODEL
# ------------------------------------------------------------

model_data = {
    "algorithm": "Pure Python Random Forest",
    "feature_names": feature_names,
    "n_estimators": forest.n_estimators,
    "trees": [tree.tree for tree in forest.trees],
    "metrics": {
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "roc_auc": float(auc)
    },
    "feature_importance": importance
}

with open(MODEL_PATH, "w") as file:

    json.dump(
        model_data,
        file,
        indent=2
    )

print("\nModel saved successfully!")
print("Location:", MODEL_PATH)

print("\n========== RANDOM FOREST COMPLETED ==========")
