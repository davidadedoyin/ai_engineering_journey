from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from projects.month6_rag_faq_bot.rag import FAQS, retrieve

app = FastAPI(title="Local FAQ RAG Bot", version="1.0.0")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/health")
def health():
    return {"status": "ok", "faq_count": len(FAQS)}


@app.post("/ask")
def ask(request: Question):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must not be blank.")
    matches = retrieve(question)
    if not matches:
        return {
            "answer": "I could not find a relevant answer in the local FAQ.",
            "sources": [],
        }
    return {
        "answer": matches[0]["answer"],
        "sources": [
            {"id": item["id"], "question": item["question"], "score": item["score"]}
            for item in matches
        ],
    }
