
# ============================================================
# HOSPITAL OPD QUEUE & NO-SHOW RECOVERY ENGINE
# STEP 2: DATA CLEANING AND FEATURE ENGINEERING
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = PROJECT_ROOT / "dataset" / "appointments.csv"

OUTPUT_PATH = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "cleaned_appointments.csv"
)

print("\n========== DATA CLEANING STARTED ==========\n")

# ------------------------------------------------------------
# 2. LOAD DATA
# ------------------------------------------------------------

df = pd.read_csv(INPUT_PATH)

print("Original dataset shape:", df.shape)

# ------------------------------------------------------------
# 3. REMOVE DUPLICATES
# ------------------------------------------------------------

duplicate_count = df.duplicated().sum()

print("Duplicate records:", duplicate_count)

df = df.drop_duplicates().copy()

# ------------------------------------------------------------
# 4. HANDLE MISSING VALUES
# ------------------------------------------------------------

print("\nMissing values before cleaning:")
print(df.isnull().sum())

# Remove records without the target variable
df = df.dropna(subset=["No-show"])

# ------------------------------------------------------------
# 5. CLEAN AGE
# ------------------------------------------------------------

print("\nInvalid negative ages:", (df["Age"] < 0).sum())

df = df[df["Age"] >= 0].copy()

# Keep age values of 100+ for now.
# They should be investigated rather than removed automatically.

# ------------------------------------------------------------
# 6. CONVERT DATE COLUMNS
# ------------------------------------------------------------

df["ScheduledDay"] = pd.to_datetime(
    df["ScheduledDay"], utc=True, errors="coerce"
)

df["AppointmentDay"] = pd.to_datetime(
    df["AppointmentDay"], utc=True, errors="coerce"
)

df = df.dropna(
    subset=["ScheduledDay", "AppointmentDay"]
).copy()

# ------------------------------------------------------------
# 7. CALCULATE CORRECT LEAD TIME
# ------------------------------------------------------------

# AppointmentDay represents a calendar date.
# Normalize both dates to midnight before subtraction.

scheduled_date = df["ScheduledDay"].dt.normalize()
appointment_date = df["AppointmentDay"].dt.normalize()

df["Lead_Time"] = (
    appointment_date - scheduled_date
).dt.days

print("\nLead time statistics:")
print(df["Lead_Time"].describe())

# Remove appointments scheduled after their appointment date
negative_lead = (df["Lead_Time"] < 0).sum()

print("Negative lead-time records:", negative_lead)

df = df[df["Lead_Time"] >= 0].copy()

# ------------------------------------------------------------
# 8. CREATE DATE FEATURES
# ------------------------------------------------------------

df["Appointment_Weekday"] = (
    df["AppointmentDay"].dt.dayofweek
)

df["Appointment_Month"] = (
    df["AppointmentDay"].dt.month
)

df["Appointment_Day"] = (
    df["AppointmentDay"].dt.day
)

df["Scheduled_Weekday"] = (
    df["ScheduledDay"].dt.dayofweek
)

# ------------------------------------------------------------
# 9. CLEAN CATEGORICAL VALUES
# ------------------------------------------------------------

df["Gender"] = df["Gender"].astype(str).str.upper().str.strip()

df["Neighbourhood"] = (
    df["Neighbourhood"].astype(str).str.strip()
)

df["No-show"] = (
    df["No-show"].astype(str).str.strip().str.title()
)

# ------------------------------------------------------------
# 10. ENCODE TARGET VARIABLE
# ------------------------------------------------------------

# Yes = 1 means patient did not attend
# No  = 0 means patient attended

df["No_Show_Target"] = df["No-show"].map({
    "Yes": 1,
    "No": 0
})

df = df.dropna(subset=["No_Show_Target"]).copy()

df["No_Show_Target"] = (
    df["No_Show_Target"].astype(int)
)

# ------------------------------------------------------------
# 11. CHECK MEDICAL FEATURES
# ------------------------------------------------------------

medical_columns = [
    "Scholarship",
    "Hipertension",
    "Diabetes",
    "Alcoholism",
    "Handcap",
    "SMS_received"
]

for column in medical_columns:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

# Fill missing binary feature values with the mode
for column in medical_columns:
    mode_value = df[column].mode()

    if not mode_value.empty:
        df[column] = df[column].fillna(mode_value.iloc[0])

# ------------------------------------------------------------
# 12. ENCODE GENDER
# ------------------------------------------------------------

df["Gender_Encoded"] = df["Gender"].map({
    "F": 0,
    "M": 1
})

# ------------------------------------------------------------
# 13. SELECT AND CHECK FEATURES
# ------------------------------------------------------------

feature_columns = [
    "Age",
    "Gender_Encoded",
    "Scholarship",
    "Hipertension",
    "Diabetes",
    "Alcoholism",
    "Handcap",
    "SMS_received",
    "Lead_Time",
    "Appointment_Weekday",
    "Appointment_Month",
    "Appointment_Day",
    "Scheduled_Weekday",
    "Neighbourhood",
    "No_Show_Target"
]

clean_df = df[feature_columns].copy()

# Check for remaining missing values
print("\nRemaining missing values:")
print(clean_df.isnull().sum())

# ------------------------------------------------------------
# 14. SAVE CLEANED DATASET
# ------------------------------------------------------------

OUTPUT_PATH.parent.mkdir(
    parents=True, exist_ok=True
)

clean_df.to_csv(OUTPUT_PATH, index=False)

# ------------------------------------------------------------
# 15. FINAL REPORT
# ------------------------------------------------------------

print("\n========== CLEANING SUMMARY ==========")

print("Cleaned records:", len(clean_df))

print(
    "Attended appointments:",
    (clean_df["No_Show_Target"] == 0).sum()
)

print(
    "No-show appointments:",
    (clean_df["No_Show_Target"] == 1).sum()
)

print(
    "No-show percentage:",
    round(clean_df["No_Show_Target"].mean() * 100, 2),
    "%"
)

print("\nFinal dataset shape:", clean_df.shape)

print("\nCleaned dataset saved successfully!")
print(OUTPUT_PATH)

print("\n========== DATA CLEANING COMPLETED ==========")
