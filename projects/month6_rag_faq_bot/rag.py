import json
from pathlib import Path
from typing import Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

FAQ_PATH = Path(__file__).with_name("faqs.json")
MIN_SCORE = 0.08


def load_faqs() -> List[Dict[str, str]]:
    with FAQ_PATH.open("r", encoding="utf-8") as file:
        faqs = json.load(file)
    if not isinstance(faqs, list) or not faqs:
        raise ValueError("FAQ data must be a non-empty JSON list.")
    for item in faqs:
        if not all(item.get(key) for key in ("id", "question", "answer")):
            raise ValueError("Each FAQ must contain an id, question, and answer.")
    return faqs


FAQS = load_faqs()
VECTORIZER = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
FAQ_MATRIX = VECTORIZER.fit_transform(
    [item["question"] + " " + item["answer"] for item in FAQS]
)


def retrieve(question: str, limit: int = 3) -> List[Dict[str, object]]:
    query = question.strip()
    if not query:
        return []
    scores = cosine_similarity(VECTORIZER.transform([query]), FAQ_MATRIX)[0]
    ranked = scores.argsort()[::-1][:limit]
    return [
        {
            "id": FAQS[index]["id"],
            "question": FAQS[index]["question"],
            "answer": FAQS[index]["answer"],
            "score": float(scores[index]),
        }
        for index in ranked
        if scores[index] >= MIN_SCORE
    ]
