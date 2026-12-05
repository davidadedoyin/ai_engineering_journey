import asyncio

import httpx
import pandas as pd

from flagship_chat_assistant.app import answer_question
from projects.month3_titanic_api import app as titanic_api
from projects.month3_titanic_api.app import Passenger, train_model
from projects.month4_sentiment_api.app import analyze_sentiment
from projects.month5_smart_reply_assistant.app import ReplyRequest, create_reply
from projects.month6_rag_faq_bot.rag import retrieve


def test_titanic_model_trains_and_predicts():
    rows = []
    for index in range(30):
        rows.append(
            {
                "Survived": index % 2,
                "Pclass": 1 + index % 3,
                "Sex": "female" if index % 2 else "male",
                "Age": 20 + index,
                "SibSp": index % 2,
                "Parch": 0,
                "Fare": 15.0 + index,
                "Embarked": ["C", "Q", "S"][index % 3],
            }
        )
    model, accuracy = train_model(pd.DataFrame(rows))
    passenger = Passenger(
        pclass=1, sex="female", age=29, sibsp=0, parch=0, fare=80, embarked="S"
    )
    prediction = model.predict_proba(pd.DataFrame([passenger.model_dump()]))[0]
    assert 0.0 <= accuracy <= 1.0
    assert abs(float(prediction.sum()) - 1.0) < 1e-9


def test_titanic_api_trains_from_kaggle_csv_and_predicts(monkeypatch):
    rows = []
    for index in range(30):
        rows.append(
            ",".join(
                [
                    str(index % 2),
                    str(1 + index % 3),
                    "female" if index % 2 else "male",
                    str(20 + index),
                    str(index % 2),
                    "0",
                    str(15 + index),
                    ["C", "Q", "S"][index % 3],
                ]
            )
        )
    csv_data = "Survived,Pclass,Sex,Age,SibSp,Parch,Fare,Embarked\n" + "\n".join(rows)
    monkeypatch.setattr(titanic_api, "model", None)

    async def send_requests():
        transport = httpx.ASGITransport(app=titanic_api.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            training = await client.post(
                "/train",
                files={"file": ("train.csv", csv_data.encode("utf-8"), "text/csv")},
            )
            prediction = await client.post(
                "/predict",
                json={
                    "pclass": 1,
                    "sex": "female",
                    "age": 29,
                    "sibsp": 0,
                    "parch": 0,
                    "fare": 80,
                    "embarked": "S",
                },
            )
        return training, prediction

    training, prediction = asyncio.run(send_requests())

    assert training.status_code == 200
    assert training.json()["status"] == "trained"
    assert prediction.status_code == 200
    assert 0 <= prediction.json()["survival_probability"] <= 1


def test_sentiment_handles_positive_negative_and_negated_terms():
    assert analyze_sentiment("This is an excellent product")["label"] == "positive"
    assert analyze_sentiment("This is a terrible product")["label"] == "negative"
    assert analyze_sentiment("This is not good")["label"] == "negative"


def test_reply_has_offline_fallback(monkeypatch):
    monkeypatch.setattr(
        "projects.month5_smart_reply_assistant.app.generate_text",
        lambda *args, **kwargs: None,
    )
    result = create_reply(ReplyRequest(message="Can we schedule a meeting?", tone="friendly"))
    assert result["mode"] == "offline"
    assert "meeting" in result["reply"].lower()


def test_rag_returns_grounded_sources_and_handles_unknown_query():
    matches = retrieve("How do I train the Titanic prediction API?")
    assert matches
    assert matches[0]["id"] == "train-api"
    assert retrieve("What is the weather on Mars today?") == []


def test_flagship_uses_local_answer_without_provider(monkeypatch):
    monkeypatch.setattr(
        "flagship_chat_assistant.app.generate_text",
        lambda *args, **kwargs: None,
    )
    response = answer_question("Where should I store API keys?")
    assert response["mode"] == "offline"
    assert response["sources"]
    assert ".env" in response["answer"]
