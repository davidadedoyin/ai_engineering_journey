from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ai_services.anthropic_client import generate_text

app = FastAPI(title="Smart Reply Assistant", version="1.0.0")


class ReplyRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    tone: Literal["professional", "friendly", "concise"] = "professional"


def offline_reply(message: str, tone: str) -> str:
    lowered = message.lower()
    if "meeting" in lowered or "schedule" in lowered:
        core = "I can help coordinate a meeting. Please share a few times that work for you."
    elif "thank" in lowered:
        core = "You're welcome. Please let me know if I can help with anything else."
    elif "?" in message:
        core = "Thanks for your question. I'll review the details and follow up shortly."
    else:
        core = "Thanks for reaching out. I've noted your message and will follow up shortly."

    if tone == "friendly":
        return "Hi! " + core
    if tone == "concise":
        return "Thanks. " + core.split(". ", 1)[-1]
    return "Hello, " + core


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/reply")
def create_reply(request: ReplyRequest):
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message must not be blank.")

    try:
        reply = generate_text(
            "Draft a concise email reply. Match the requested tone. Do not invent facts or commitments.",
            "Tone: " + request.tone + "\nIncoming message:\n" + message,
            max_tokens=250,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return {
        "reply": reply or offline_reply(message, request.tone),
        "mode": "anthropic" if reply else "offline",
        "tone": request.tone,
    }
