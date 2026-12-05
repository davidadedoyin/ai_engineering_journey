import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


def generate_text(system_prompt: str, user_prompt: str, max_tokens: int = 400) -> Optional[str]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None

    model = os.getenv("ANTHROPIC_MODEL")
    if not model:
        raise RuntimeError("ANTHROPIC_MODEL must be set when ANTHROPIC_API_KEY is configured.")

    try:
        from anthropic import Anthropic
    except ImportError as exc:
        raise RuntimeError(
            "Anthropic is enabled but its SDK is not installed. Run: pip install anthropic"
        ) from exc

    response = Anthropic(api_key=api_key).messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    text_blocks = [block.text for block in response.content if getattr(block, "type", None) == "text"]
    if not text_blocks:
        raise RuntimeError("Anthropic returned no text content.")
    return "\n".join(text_blocks).strip()
