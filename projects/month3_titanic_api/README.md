# Month 3: Titanic Survival API

Train a logistic-regression pipeline on a Titanic CSV, then serve survival predictions over HTTP. The model stays in memory and must be trained again after restarting the API.

## Data

Download `train.csv` from the Kaggle Titanic competition. It must include `Survived`, `Pclass`, `Sex`, `Age`, `SibSp`, `Parch`, `Fare`, and `Embarked` (column names are matched case-insensitively). The API uses a stratified holdout split and reports its accuracy as a basic learning metric.

## Run

From the repository root:

```bash
uvicorn projects.month3_titanic_api.app:app --reload
```

Train the model:

```bash
curl.exe -F "file=@train.csv" http://127.0.0.1:8000/train
```

Predict after training:

```bash
curl.exe -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d "{\"pclass\":1,\"sex\":\"female\",\"age\":29,\"sibsp\":0,\"parch\":0,\"fare\":80,\"embarked\":\"S\"}"
```

Open `http://127.0.0.1:8000/docs` for the interactive API.

## Limitations

The model is a teaching baseline trained on user-supplied data. It is not persisted, calibrated, or suitable for real-world decisions. Its holdout score is not a guarantee of generalization.
