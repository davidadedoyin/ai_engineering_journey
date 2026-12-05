# Month 5: Smart Reply Assistant

Draft a short reply in a professional, friendly, or concise tone. By default, the API uses local rules and works offline. If Anthropic is configured, it uses the optional provider instead.

## Run offline

From the repository root:

```bash
uvicorn projects.month5_smart_reply_assistant.app:app --reload
```

```bash
curl.exe -X POST http://127.0.0.1:8000/reply -H "Content-Type: application/json" -d "{\"message\":\"Could we schedule a meeting next week?\",\"tone\":\"friendly\"}"
```

## Enable Anthropic

Install the optional SDK with `python -m pip install anthropic`. Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in the repository's ignored `.env` file, then restart the API. Keep credentials private.

Open `http://127.0.0.1:8000/docs` for the interactive API.

## Limitations

The offline implementation uses simple rules and produces generic drafts. Generated replies can be inaccurate; review them before sending. The optional provider requires an internet connection and valid credentials.
