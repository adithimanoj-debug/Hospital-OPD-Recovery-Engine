
# ============================================================
# HOSPITAL OPD QUEUE & NO-SHOW RECOVERY ENGINE
# STEP 3: SQL DATABASE CREATION AND DATA LOADING
# ============================================================

import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text, inspect

# ------------------------------------------------------------
# 1. DEFINE PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = (
    PROJECT_ROOT / "backend" / "data"
    / "cleaned_appointments.csv"
)

DB_PATH = (
    PROJECT_ROOT / "backend" / "data"
    / "hospital_opd.db"
)

print("\n========== SQL DATABASE SETUP ==========\n")

# ------------------------------------------------------------
# 2. CHECK CSV FILE
# ------------------------------------------------------------

if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"Cleaned dataset not found: {CSV_PATH}"
    )

# ------------------------------------------------------------
# 3. CREATE SQLITE DATABASE
# ------------------------------------------------------------

engine = create_engine(
    f"sqlite:///{DB_PATH}"
)

print("SQLite database created successfully!")

# ------------------------------------------------------------
# 4. LOAD CLEANED DATASET
# ------------------------------------------------------------

df = pd.read_csv(CSV_PATH)

print("CSV records loaded:", len(df))

# ------------------------------------------------------------
# 5. INSERT DATA INTO SQL TABLE
# ------------------------------------------------------------

df.to_sql(
    name="appointments",
    con=engine,
    if_exists="replace",
    index=False
)

print("Appointment records inserted successfully!")

# ------------------------------------------------------------
# 6. CHECK DATABASE TABLES
# ------------------------------------------------------------

inspector = inspect(engine)

print("\n========== DATABASE TABLES ==========")

print(inspector.get_table_names())

# ------------------------------------------------------------
# 7. COUNT TOTAL APPOINTMENTS
# ------------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(
        text("SELECT COUNT(*) FROM appointments")
    )

    total = result.scalar()

    print("\nTotal appointments in SQL:", total)

# ------------------------------------------------------------
# 8. NO-SHOW ANALYSIS USING SQL
# ------------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(text("""
        SELECT
            No_Show_Target,
            COUNT(*) AS total_appointments
        FROM appointments
        GROUP BY No_Show_Target
    """))

    print("\n========== SQL NO-SHOW ANALYSIS ==========")

    for row in result:
        print(row)

# ------------------------------------------------------------
# 9. AVERAGE AGE ANALYSIS
# ------------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(text("""
        SELECT
            ROUND(AVG(Age), 2) AS average_age
        FROM appointments
    """))

    print("\nAverage patient age:", result.scalar())

# ------------------------------------------------------------
# 10. LEAD TIME ANALYSIS
# ------------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(text("""
        SELECT
            ROUND(AVG(Lead_Time), 2) AS average_lead_time
        FROM appointments
    """))

    print(
        "Average appointment lead time:",
        result.scalar(),
        "days"
    )

# ------------------------------------------------------------
# 11. NO-SHOW RATE USING SQL
# ------------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(text("""
        SELECT
            ROUND(
                100.0 * SUM(No_Show_Target)
                / COUNT(*), 2
            ) AS no_show_percentage
        FROM appointments
    """))

    print(
        "\nSQL No-Show Rate:",
        result.scalar(),
        "%"
    )

# ------------------------------------------------------------
# 12. DISPLAY SAMPLE RECORDS
# ------------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(text("""
        SELECT
            Age,
            Lead_Time,
            Appointment_Weekday,
            No_Show_Target
        FROM appointments
        LIMIT 5
    """))

    print("\n========== SAMPLE SQL RECORDS ==========")

    for row in result:
        print(row)

# ------------------------------------------------------------
# 13. FINAL STATUS
# ------------------------------------------------------------

print("\n========== DATABASE SUMMARY ==========")

print("Database:", DB_PATH)
print("Table: appointments")
print("Records:", total)

print("\nSQL DATABASE SETUP COMPLETED SUCCESSFULLY!")

engine.dispose()
