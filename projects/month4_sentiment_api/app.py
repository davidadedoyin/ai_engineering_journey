import re
from typing import Dict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

POSITIVE_WORDS = {
    "amazing", "awesome", "best", "enjoy", "excellent", "good", "great", "happy",
    "love", "loved", "nice", "perfect", "recommend", "thank", "wonderful",
}
NEGATIVE_WORDS = {
    "awful", "bad", "broken", "disappointed", "hate", "hated", "horrible", "poor",
    "problem", "terrible", "worse", "worst",
}
NEGATIONS = {"cannot", "don't", "doesn't", "hardly", "isn't", "never", "no", "not"}
app = FastAPI(title="Offline Sentiment API", version="1.0.0")


class SentimentRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


def analyze_sentiment(text: str) -> Dict[str, object]:
    tokens = re.findall(r"[a-z']+", text.lower())
    positive = 0
    negative = 0
    for index, token in enumerate(tokens):
        score = 1 if token in POSITIVE_WORDS else -1 if token in NEGATIVE_WORDS else 0
        if score and any(word in NEGATIONS for word in tokens[max(0, index - 3):index]):
            score *= -1
        positive += score > 0
        negative += score < 0

    total = positive + negative
    score = (positive - negative) / total if total else 0.0
    label = "positive" if score > 0.15 else "negative" if score < -0.15 else "neutral"
    return {
        "label": label,
        "score": round(score, 4),
        "confidence": round(abs(score), 4),
        "positive_terms": positive,
        "negative_terms": negative,
        "method": "offline_lexicon",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(request: SentimentRequest):
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Text must not be blank.")
    return analyze_sentiment(text)
