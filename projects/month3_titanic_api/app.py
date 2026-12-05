from io import BytesIO
from typing import Literal, Optional, Tuple

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FEATURE_COLUMNS = ["pclass", "sex", "age", "sibsp", "parch", "fare", "embarked"]
NUMERIC_COLUMNS = ["pclass", "age", "sibsp", "parch", "fare"]
CATEGORICAL_COLUMNS = ["sex", "embarked"]

app = FastAPI(title="Titanic Survival API", version="1.0.0")
model: Optional[Pipeline] = None


class Passenger(BaseModel):
    pclass: int = Field(ge=1, le=3)
    sex: Literal["female", "male"]
    age: Optional[float] = Field(default=None, ge=0, le=100)
    sibsp: int = Field(default=0, ge=0)
    parch: int = Field(default=0, ge=0)
    fare: float = Field(ge=0)
    embarked: Optional[Literal["C", "Q", "S"]] = None


def train_model(data: pd.DataFrame) -> Tuple[Pipeline, float]:
    normalized_columns = [str(column).strip().lower() for column in data.columns]
    if len(set(normalized_columns)) != len(normalized_columns):
        raise ValueError("CSV column names must be unique, ignoring case and whitespace.")
    data = data.copy()
    data.columns = normalized_columns

    required = FEATURE_COLUMNS + ["survived"]
    missing = sorted(set(required) - set(data.columns))
    if missing:
        raise ValueError("CSV is missing required columns: " + ", ".join(missing))

    clean = data[required].dropna(subset=["survived"]).copy()
    clean["survived"] = pd.to_numeric(clean["survived"], errors="coerce")
    clean = clean.dropna(subset=["survived"])
    if not clean["survived"].isin([0, 1]).all():
        raise ValueError("'survived' values must be 0 or 1.")
    if len(clean) < 10 or clean["survived"].value_counts().min() < 2:
        raise ValueError("Training requires at least 10 rows and 2 examples of each outcome.")

    features = clean[FEATURE_COLUMNS]
    labels = clean["survived"].astype(int)
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    classifier = Pipeline(
        steps=[
            (
                "features",
                ColumnTransformer(
                    transformers=[
                        ("numeric", numeric, NUMERIC_COLUMNS),
                        ("categorical", categorical, CATEGORICAL_COLUMNS),
                    ]
                ),
            ),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )
    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.2, random_state=42, stratify=labels
    )
    classifier.fit(x_train, y_train)
    return classifier, float(classifier.score(x_test, y_test))


@app.get("/health")
def health():
    return {"status": "ok", "model_trained": model is not None}


@app.post("/train")
async def train(file: UploadFile = File(...)):
    global model
    contents = await file.read(10 * 1024 * 1024 + 1)
    if not contents:
        raise HTTPException(status_code=422, detail="Upload a non-empty Titanic CSV file.")
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="CSV uploads must be 10 MB or smaller.")
    try:
        data = pd.read_csv(BytesIO(contents))
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise HTTPException(status_code=422, detail="The uploaded file is not a valid CSV.") from exc
    try:
        trained_model, accuracy = train_model(data)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    model = trained_model
    return {"status": "trained", "rows": len(data), "holdout_accuracy": accuracy}


@app.post("/predict")
def predict(passenger: Passenger):
    if model is None:
        raise HTTPException(status_code=409, detail="Train the model with POST /train before predicting.")

    features = pd.DataFrame([passenger.model_dump()])
    probabilities = model.predict_proba(features)[0]
    classes = model.named_steps["classifier"].classes_
    survival_probability = float(probabilities[list(classes).index(1)])
    return {
        "survived": survival_probability >= 0.5,
        "survival_probability": survival_probability,
    }
