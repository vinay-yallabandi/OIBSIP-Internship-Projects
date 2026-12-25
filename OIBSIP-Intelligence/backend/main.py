from pathlib import Path
from contextlib import asynccontextmanager
import math

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"

HOUSE_MODEL_PATH = MODEL_DIR / "house" / "linear_regression.joblib"
WINE_MODEL_PATH = MODEL_DIR / "wine" / "random_forest_model.joblib"
FRAUD_MODEL_PATH = MODEL_DIR / "fraud" / "random_forest_model.joblib"

HOUSE_NUMERIC = [
    "OverallQual", "GrLivArea", "GarageCars", "GarageArea",
    "TotalBsmtSF", "1stFlrSF", "FullBath", "TotRmsAbvGrd",
    "YearBuilt", "YearRemodAdd", "LotArea", "LotFrontage",
    "BedroomAbvGr"
]

HOUSE_CATEGORICAL = [
    "Neighborhood", "MSZoning", "HouseStyle", "KitchenQual",
    "ExterQual", "Foundation", "GarageType", "SaleCondition"
]

HOUSE_FEATURES = HOUSE_NUMERIC + HOUSE_CATEGORICAL

WINE_NUMERIC = [
    "fixed acidity", "volatile acidity", "citric acid",
    "residual sugar", "chlorides", "free sulfur dioxide",
    "total sulfur dioxide", "density", "pH", "sulphates",
    "alcohol"
]

WINE_FEATURES = WINE_NUMERIC + ["wine_type"]

FRAUD_FEATURES = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]

models = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    for name, path in {
        "house": HOUSE_MODEL_PATH,
        "wine": WINE_MODEL_PATH,
        "fraud": FRAUD_MODEL_PATH,
    }.items():
        if not path.exists():
            raise RuntimeError(f"Model file not found: {path}")
        models[name] = joblib.load(path)

    yield
    models.clear()


app = FastAPI(
    title="OIBSIP Intelligence API",
    description="Machine Learning Prediction API for House Price, Wine Quality and Credit Card Fraud Detection.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)



HOUSE_ALLOWED = {
    "Neighborhood": "Blmngtn Blueste BrDale BrkSide ClearCr CollgCr Crawfor Edwards Gilbert IDOTRR MeadowV Mitchel NAmes NPkVill NWAmes NoRidge NridgHt OldTown SWISU Sawyer SawyerW Somerst StoneBr Timber Veenker".split(),
    "MSZoning": ["C (all)", "FV", "RH", "RL", "RM"],
    "HouseStyle": "1.5Fin 1.5Unf 1Story 2.5Fin 2.5Unf 2Story SFoyer SLvl".split(),
    "KitchenQual": ["Ex", "Fa", "Gd", "TA"],
    "ExterQual": ["Ex", "Fa", "Gd", "TA"],
    "Foundation": ["BrkTil", "CBlock", "PConc", "Slab", "Stone", "Wood"],
    "GarageType": ["2Types", "Attchd", "Basment", "BuiltIn", "CarPort", "Detchd", "NoGarage"],
    "SaleCondition": ["Abnorml", "AdjLand", "Alloca", "Family", "Normal", "Partial"],
}


def validate_fields(data: dict, expected: list, project: str):
    if not isinstance(data, dict):
        raise HTTPException(status_code=422, detail="Request body must be a JSON object.")

    data = dict(data)

    missing = sorted(set(expected) - set(data))
    extra = sorted(set(data) - set(expected))

    if missing or extra:
        raise HTTPException(
            status_code=422,
            detail={"missing_fields": missing, "unexpected_fields": extra},
        )

    categorical = HOUSE_CATEGORICAL if project == "house" else (
        ["wine_type"] if project == "wine" else []
    )

    for key in categorical:
        value = data[key]
        if not isinstance(value, str) or not value.strip():
            raise HTTPException(
                status_code=422,
                detail=f"{key} must be a non-empty string."
            )

        value = value.strip()

        if project == "house" and value not in HOUSE_ALLOWED[key]:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid value for {key}. Allowed values: {HOUSE_ALLOWED[key]}"
            )

        if project == "wine" and value.lower() not in {"red", "white"}:
            raise HTTPException(
                status_code=422,
                detail="wine_type must be Red or White."
            )

        if project == "wine":
            data[key] = value.capitalize()

    numeric_fields = set(expected) - set(categorical)

    for key in numeric_fields:
        value = data[key]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HTTPException(
                status_code=422,
                detail=f"{key} must be numeric."
            )

        if not math.isfinite(float(value)):
            raise HTTPException(
                status_code=422,
                detail=f"{key} must be a finite number."
            )

    return data


@app.get("/")
def root():
    return {
        "message": "Welcome to OIBSIP Intelligence API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "models_loaded": list(models.keys()),
        "model_count": len(models),
    }


@app.post("/predict/house")
def predict_house(data: dict):
    data = validate_fields(data, HOUSE_FEATURES, "house")
    frame = pd.DataFrame([data], columns=HOUSE_FEATURES)

    try:
        prediction = float(models["house"].predict(frame)[0])
        return {
            "project": "House Price Prediction",
            "predicted_sale_price": round(prediction, 2),
            "currency": "USD",
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"House prediction failed: {str(exc)}")


@app.post("/predict/wine")
def predict_wine(data: dict):
    data = validate_fields(data, WINE_FEATURES, "wine")
    frame = pd.DataFrame([data], columns=WINE_FEATURES)

    try:
        model = models["wine"]
        prediction = int(model.predict(frame)[0])
        result = {
            "project": "Wine Quality Prediction",
            "predicted_quality": prediction,
        }

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(frame)[0]
            classes = model.classes_
            result["confidence"] = round(float(np.max(probabilities)), 4)
            result["class_probabilities"] = {
                str(int(label)): round(float(probability), 4)
                for label, probability in zip(classes, probabilities)
            }

        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Wine prediction failed: {str(exc)}")


@app.post("/predict/fraud")
def predict_fraud(data: dict):
    data = validate_fields(data, FRAUD_FEATURES, "fraud")
    frame = pd.DataFrame([data], columns=FRAUD_FEATURES)

    try:
        model = models["fraud"]
        prediction = int(model.predict(frame)[0])
        result = {
            "project": "Credit Card Fraud Detection",
            "prediction": prediction,
            "prediction_label": "Fraud" if prediction == 1 else "Normal",
        }

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(frame)[0]
            classes = list(model.classes_)
            if 1 in classes:
                result["fraud_probability"] = round(
                    float(probabilities[classes.index(1)]), 6
                )

        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Fraud prediction failed: {str(exc)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
