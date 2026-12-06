
import hmac
import os

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

from ai_services.anthropic_client import generate_text
from projects.month6_rag_faq_bot.rag import retrieve

# Load environment variables from .env
load_dotenv()

app = FastAPI(
    title="AI Engineering Journey Assistant",
    version="1.0.0"
)

# Read the API key from the environment
APP_API_KEY = os.getenv("APP_API_KEY", "").strip()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


# Read the API key supplied in the request header
api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verify_api_key(api_key: str | None = Depends(api_key_header)):
    if not APP_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="API authentication is not configured."
        )

    if not api_key or not hmac.compare_digest(api_key, APP_API_KEY):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key."
        )


def answer_question(message: str):
    sources = retrieve(message)

    if not sources:
        return {
            "answer": "I could not find a relevant answer in the local knowledge base.",
            "sources": [],
            "mode": "offline",
        }

    context = "\n\n".join(
        "[" + str(item["id"]) + "] " + str(item["answer"])
        for item in sources
    )

    try:
        answer = generate_text(
            "Answer using only the supplied FAQ context. "
            "If it does not contain the answer, say so. "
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
    return {
        "status": "ok",
        "knowledge_base": "local_faq"
    }


@app.post("/chat", dependencies=[Depends(verify_api_key)])
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=422,
            detail="Message must not be blank."
        )

    return answer_question(message)
