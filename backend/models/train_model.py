
# ============================================================
# HOSPITAL OPD QUEUE & NO-SHOW RECOVERY ENGINE
# STEP 4: MACHINE LEARNING MODEL TRAINING
# ============================================================

import json
import joblib
import pandas as pd

from pathlib import Path
from sqlalchemy import create_engine

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "backend" / "data" / "hospital_opd.db"

MODEL_DIR = PROJECT_ROOT / "backend" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("\n========== HOSPITAL OPD ML TRAINING ==========\n")

# ------------------------------------------------------------
# 2. LOAD DATA FROM SQL DATABASE
# ------------------------------------------------------------

engine = create_engine(f"sqlite:///{DB_PATH}")

df = pd.read_sql(
    "SELECT * FROM appointments",
    engine
)

engine.dispose()

print("SQL data loaded successfully!")
print("Dataset shape:", df.shape)

# ------------------------------------------------------------
# 3. SELECT INPUT FEATURES AND TARGET
# ------------------------------------------------------------

# SMS_received is intentionally excluded from this
# baseline model because the model predicts at booking time.
# A future model can evaluate reminder status separately.

numeric_features = [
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

categorical_features = [
    "Neighbourhood"
]

target = "No_Show_Target"

X = df[numeric_features + categorical_features].copy()

y = df[target].astype(int)

print("\nInput features:", X.shape[1])
print("Target distribution:")
print(y.value_counts())

# ------------------------------------------------------------
# 4. SPLIT TRAINING AND TEST DATA
# ------------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# ------------------------------------------------------------
# 5. PREPROCESSING
# ------------------------------------------------------------

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_transformer, numeric_features),
        ("categorical", categorical_transformer, categorical_features)
    ]
)

# ------------------------------------------------------------
# 6. DEFINE MODELS
# ------------------------------------------------------------

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=18,
        min_samples_leaf=5,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    )
}

results = {}
trained_models = {}

# ------------------------------------------------------------
# 7. TRAIN AND EVALUATE
# ------------------------------------------------------------

for model_name, classifier in models.items():

    print(f"\n========== {model_name} ==========")

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])

    # Train model
    pipeline.fit(X_train, y_train)

    # Predictions
    predictions = pipeline.predict(X_test)

    probabilities = pipeline.predict_proba(X_test)[:, 1]

    # Evaluation
    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    auc = roc_auc_score(y_test, probabilities)

    # Store metrics
    results[model_name] = {
        "accuracy": round(float(accuracy), 4),
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1_score": round(float(f1), 4),
        "roc_auc": round(float(auc), 4)
    }

    trained_models[model_name] = pipeline

    print("Accuracy :", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall   :", round(recall, 4))
    print("F1 Score :", round(f1, 4))
    print("ROC-AUC  :", round(auc, 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

# ------------------------------------------------------------
# 8. COMPARE MODELS
# ------------------------------------------------------------

print("\n========== MODEL COMPARISON ==========")

comparison = pd.DataFrame(results).T

print(comparison)

# ------------------------------------------------------------
# 9. SELECT BEST MODEL
# ------------------------------------------------------------

best_model_name = max(
    results,
    key=lambda name: results[name]["roc_auc"]
)

best_model = trained_models[best_model_name]

print("\nBest model:", best_model_name)

# ------------------------------------------------------------
# 10. SAVE TRAINED MODELS
# ------------------------------------------------------------

for name, pipeline in trained_models.items():

    filename = (
        "logistic_model.pkl"
        if name == "Logistic Regression"
        else "random_forest_model.pkl"
    )

    joblib.dump(
        pipeline,
        MODEL_DIR / filename
    )

# Save selected model separately
joblib.dump(
    best_model,
    MODEL_DIR / "best_model.pkl"
)

# Save evaluation metrics
with open(
    MODEL_DIR / "model_metrics.json",
    "w"
) as file:

    json.dump({
        "best_model": best_model_name,
        "metrics": results
    }, file, indent=4)

print("\nAll trained models saved successfully!")

print("\n========== TRAINING COMPLETED ==========")
