from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ai_services.anthropic_client import generate_text
from projects.month6_rag_faq_bot.rag import retrieve

app = FastAPI(title="AI Engineering Journey Assistant", version="1.0.0")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


def answer_question(message: str):
    sources = retrieve(message)
    if not sources:
        return {
            "answer": "I could not find a relevant answer in the local knowledge base.",
            "sources": [],
            "mode": "offline",
        }

    context = "\n\n".join(
        "[" + str(item["id"]) + "] " + str(item["answer"]) for item in sources
    )
    try:
        answer = generate_text(
            "Answer using only the supplied FAQ context. If it does not contain the answer, say so. "
            "Cite supporting FAQ IDs in square brackets.",
            "Question:\n" + message + "\n\nFAQ context:\n" + context,
            max_tokens=400,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if answer:
        return {
            "answer": answer,
            "sources": [item["id"] for item in sources],
            "mode": "anthropic",
        }
    return {
        "answer": sources[0]["answer"],
        "sources": [item["id"] for item in sources],
        "mode": "offline",
    }


@app.get("/health")
def health():
    return {"status": "ok", "knowledge_base": "local_faq"}


@app.post("/chat")
def chat(request: ChatRequest):
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message must not be blank.")
    return answer_question(message)
