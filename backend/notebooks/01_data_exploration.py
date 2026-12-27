
# ============================================================
# HOSPITAL OPD QUEUE & NO-SHOW RECOVERY ENGINE
# STEP 1: DATA EXPLORATION
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# 1. LOAD DATASET
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = PROJECT_ROOT / "dataset" / "appointments.csv"

print("\n========== HOSPITAL OPD DATA EXPLORATION ==========\n")

df = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")

# ------------------------------------------------------------
# 2. BASIC DATASET INFORMATION
# ------------------------------------------------------------

print("\n========== DATASET SHAPE ==========")

print("Total Records:", df.shape[0])
print("Total Columns:", df.shape[1])

print("\n========== FIRST 5 RECORDS ==========")

print(df.head())

# ------------------------------------------------------------
# 3. COLUMN INFORMATION
# ------------------------------------------------------------

print("\n========== COLUMN NAMES ==========")

print(df.columns.tolist())

print("\n========== DATA TYPES ==========")

print(df.dtypes)

# ------------------------------------------------------------
# 4. MISSING VALUE ANALYSIS
# ------------------------------------------------------------

print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())

total_missing = df.isnull().sum().sum()

print("\nTotal Missing Values:", total_missing)

# ------------------------------------------------------------
# 5. DUPLICATE RECORD ANALYSIS
# ------------------------------------------------------------

print("\n========== DUPLICATE RECORDS ==========")

duplicates = df.duplicated().sum()

print("Total Duplicate Records:", duplicates)

# ------------------------------------------------------------
# 6. PATIENT AGE ANALYSIS
# ------------------------------------------------------------

print("\n========== AGE ANALYSIS ==========")

print(df["Age"].describe())

print("\nNegative Age Records:", (df["Age"] < 0).sum())

# ------------------------------------------------------------
# 7. NO-SHOW ANALYSIS
# ------------------------------------------------------------

print("\n========== APPOINTMENT ATTENDANCE ==========")

print(df["No-show"].value_counts())

attendance_percentage = (
    df["No-show"].value_counts(normalize=True) * 100
)

print("\nAttendance Percentage:")

print(attendance_percentage.round(2))

# ------------------------------------------------------------
# 8. GENDER ANALYSIS
# ------------------------------------------------------------

print("\n========== GENDER DISTRIBUTION ==========")

print(df["Gender"].value_counts())

# ------------------------------------------------------------
# 9. APPOINTMENT DATE ANALYSIS
# ------------------------------------------------------------

print("\n========== DATE ANALYSIS ==========")

df["ScheduledDay"] = pd.to_datetime(
    df["ScheduledDay"],
    utc=True
)

df["AppointmentDay"] = pd.to_datetime(
    df["AppointmentDay"],
    utc=True
)

df["Lead_Time"] = (
    df["AppointmentDay"] - df["ScheduledDay"]
).dt.total_seconds() / 86400

print("\nLead Time Statistics:")

print(df["Lead_Time"].describe())

# ------------------------------------------------------------
# 10. FINAL SUMMARY
# ------------------------------------------------------------

print("\n========== FINAL SUMMARY ==========")

print("Total Appointments:", len(df))

print("Total No-Shows:", (df["No-show"] == "Yes").sum())

print(
    "No-Show Rate:",
    round((df["No-show"] == "Yes").mean() * 100, 2),
    "%"
)

print("\nDATA EXPLORATION COMPLETED SUCCESSFULLY!")

# ------------------------------------------------------------
# 11. SAVE CLEAN EXPLORATION DATA
# ------------------------------------------------------------

OUTPUT_PATH = PROJECT_ROOT / "backend" / "data" / "explored_appointments.csv"

df.to_csv(OUTPUT_PATH, index=False)

print("\nExploration dataset saved at:", OUTPUT_PATH)
