
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.services.prediction_service import (
    predict_no_show,
    FEATURE_NAMES
)

# --------------------------------------------------
# 1. CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Hospital OPD No-Show Recovery Engine",
    description="ML-powered appointment no-show prediction API",
    version="1.0.0"
)

# --------------------------------------------------
# 2. ENABLE CORS FOR REACT FRONTEND
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# 3. LOAD AVAILABLE NEIGHBOURHOODS
# --------------------------------------------------

predict_feature_names = set(FEATURE_NAMES)

neighbourhood_features = {
    feature.replace("Neighbourhood_", "", 1)
    for feature in FEATURE_NAMES
    if feature.startswith("Neighbourhood_")
}

# --------------------------------------------------
# 4. APPOINTMENT INPUT VALIDATION
# --------------------------------------------------

class AppointmentInput(BaseModel):

    Age: float = Field(ge=0, le=120)
    Gender_Encoded: int = Field(ge=0, le=1)

    Scholarship: int = Field(ge=0, le=1)
    Hipertension: int = Field(ge=0, le=1)
    Diabetes: int = Field(ge=0, le=1)
    Alcoholism: int = Field(ge=0, le=1)
    Handcap: int = Field(ge=0, le=4)

    Lead_Time: float = Field(ge=0)

    Appointment_Weekday: int = Field(ge=0, le=6)
    Appointment_Month: int = Field(ge=1, le=12)
    Appointment_Day: int = Field(ge=1, le=31)
    Scheduled_Weekday: int = Field(ge=0, le=6)

    Neighbourhood: str


# --------------------------------------------------
# 5. HOME ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Hospital OPD No-Show Recovery Engine API is running",
        "status": "success"
    }


# --------------------------------------------------
# 6. HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/api/health")
def health():

    return {
        "status": "healthy",
        "service": "OPD Prediction API"
    }


# --------------------------------------------------
# 7. GET AVAILABLE NEIGHBOURHOODS
# --------------------------------------------------

@app.get("/api/neighbourhoods")
def get_neighbourhoods():

    return {
        "success": True,
        "neighbourhoods": sorted(neighbourhood_features)
    }


# --------------------------------------------------
# 8. NO-SHOW PREDICTION ENDPOINT
# --------------------------------------------------

@app.post("/api/predict")
def predict_appointment(data: AppointmentInput):

    try:

        patient_data = data.model_dump()

        neighbourhood = patient_data.pop("Neighbourhood")

        neighbourhood_feature = (
            f"Neighbourhood_{neighbourhood}"
        )

        if neighbourhood_feature not in predict_feature_names:

            raise HTTPException(
                status_code=400,
                detail="Unknown neighbourhood. Please select a valid neighbourhood."
            )

        # Activate the selected neighbourhood feature
        patient_data[neighbourhood_feature] = 1

        # Generate prediction
        result = predict_no_show(patient_data)

        return {
            "success": True,
            "message": "Prediction generated successfully",
            "result": result
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
