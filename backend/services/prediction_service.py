
import json
import numpy as np

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = ROOT / "backend" / "models" / "random_forest_model.json"

# Load the trained model
with open(MODEL_PATH, "r") as file:
    MODEL = json.load(file)

FEATURE_NAMES = MODEL["feature_names"]
TREES = MODEL["trees"]


def predict_tree(tree, row):

    node = tree

    while "feature" in node:

        feature_index = node["feature"]
        threshold = node["threshold"]

        if row[feature_index] <= threshold:
            node = node["left"]
        else:
            node = node["right"]

    return node["probability"]


def predict_no_show(patient_data):

    # Convert input into model feature order
    row = np.zeros(len(FEATURE_NAMES), dtype=float)

    for index, feature in enumerate(FEATURE_NAMES):

        if feature in patient_data:
            row[index] = float(patient_data[feature])

    # Predict using every decision tree
    tree_predictions = [
        predict_tree(tree, row)
        for tree in TREES
    ]

    probability = float(np.mean(tree_predictions))

    # Determine risk level
    if probability < 0.20:
        risk = "Low"

    elif probability < 0.50:
        risk = "Moderate"

    else:
        risk = "High"

    return {
        "no_show_probability": round(probability, 4),
        "attendance_probability": round(1 - probability, 4),
        "risk_level": risk,
        "prediction": (
            "Likely No-Show"
            if probability >= 0.50
            else "Likely Attend"
        )
    }


if __name__ == "__main__":

    sample_patient = {
        "Age": 35,
        "Gender_Encoded": 0,
        "Scholarship": 0,
        "Hipertension": 0,
        "Diabetes": 0,
        "Alcoholism": 0,
        "Handcap": 0,
        "Lead_Time": 15,
        "Appointment_Weekday": 2,
        "Appointment_Month": 6,
        "Appointment_Day": 15,
        "Scheduled_Weekday": 1
    }

    # Add neighbourhood features
    for feature in FEATURE_NAMES:

        if feature.startswith("Neighbourhood_"):
            sample_patient[feature] = 0

    result = predict_no_show(sample_patient)

    print("\n========== OPD NO-SHOW PREDICTION ==========")

    print("Prediction:", result["prediction"])
    print("Risk Level:", result["risk_level"])

    print(
        "No-Show Probability:",
        result["no_show_probability"] * 100,
        "%"
    )

    print(
        "Attendance Probability:",
        result["attendance_probability"] * 100,
        "%"
    )
