import asyncio

import httpx
import pandas as pd

from flagship_chat_assistant.app import app as flagship_app, answer_question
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


def test_rag_retrieves_exact_api_key_question():
    matches = retrieve("Where should I store API keys?")

    assert matches
    assert matches[0]["id"] == "api-key"


def test_rag_understands_different_wording():
    matches = retrieve("How do I keep my secret keys safe?")

    assert matches
    assert matches[0]["id"] == "api-key"


def test_rag_handles_empty_question():
    assert retrieve("") == []
    assert retrieve("   ") == []


def test_rag_respects_result_limit():
    matches = retrieve("API", limit=1)

    assert len(matches) <= 1


def test_rag_rejects_results_below_threshold(monkeypatch):
    monkeypatch.setattr(
        "projects.month6_rag_faq_bot.rag.MIN_SCORE",
        1.0,
    )

    assert retrieve("Where should I store API keys?") == []



def test_chat_rejects_missing_api_key(monkeypatch):
    monkeypatch.setattr(
        "flagship_chat_assistant.app.APP_API_KEY",
        "test-secret",
    )

    async def send_request():
        transport = httpx.ASGITransport(app=flagship_app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.post(
                "/chat",
                json={"message": "Where should I store API keys?"},
            )

    response = asyncio.run(send_request())

    assert response.status_code == 401


def test_chat_rejects_invalid_api_key(monkeypatch):
    monkeypatch.setattr(
        "flagship_chat_assistant.app.APP_API_KEY",
        "test-secret",
    )

    async def send_request():
        transport = httpx.ASGITransport(app=flagship_app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.post(
                "/chat",
                headers={"X-API-Key": "wrong-secret"},
                json={"message": "Where should I store API keys?"},
            )

    response = asyncio.run(send_request())

    assert response.status_code == 401


def test_chat_accepts_valid_api_key_offline(monkeypatch):
    monkeypatch.setattr(
        "flagship_chat_assistant.app.APP_API_KEY",
        "test-secret",
    )
    monkeypatch.setattr(
        "flagship_chat_assistant.app.generate_text",
        lambda *args, **kwargs: None,
    )

    async def send_request():
        transport = httpx.ASGITransport(app=flagship_app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.post(
                "/chat",
                headers={"X-API-Key": "test-secret"},
                json={"message": "Where should I store API keys?"},
            )

    response = asyncio.run(send_request())

    assert response.status_code == 200
    assert response.json()["mode"] == "offline"
    assert "api-key" in response.json()["sources"]



def test_health_endpoint_is_public():
    async def send_request():
        transport = httpx.ASGITransport(app=flagship_app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.get("/health")

    response = asyncio.run(send_request())

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_returns_503_when_api_key_not_configured(monkeypatch):
    monkeypatch.setattr(
        "flagship_chat_assistant.app.APP_API_KEY",
        "",
    )

    async def send_request():
        transport = httpx.ASGITransport(app=flagship_app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.post(
                "/chat",
                headers={"X-API-Key": "test-secret"},
                json={"message": "Where should I store API keys?"},
            )

    response = asyncio.run(send_request())

    assert response.status_code == 503


def test_chat_rejects_blank_message(monkeypatch):
    monkeypatch.setattr(
        "flagship_chat_assistant.app.APP_API_KEY",
        "test-secret",
    )

    async def send_request():
        transport = httpx.ASGITransport(app=flagship_app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.post(
                "/chat",
                headers={"X-API-Key": "test-secret"},
                json={"message": "   "},
            )

    response = asyncio.run(send_request())

    assert response.status_code == 422
