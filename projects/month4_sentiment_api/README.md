# Month 4: Sentiment Analysis API

This local API classifies text as positive, negative, or neutral using a small transparent word lexicon. It needs no model download, network access, or API key.

## Run

From the repository root:

```bash
uvicorn projects.month4_sentiment_api.app:app --reload
```

Example:

```bash
curl.exe -X POST http://127.0.0.1:8000/analyze -H "Content-Type: application/json" -d "{\"text\":\"I love this excellent project\"}"
```

Open `http://127.0.0.1:8000/docs` for the interactive API.

## Limitations

The lexicon is deliberately small and does not understand context, sarcasm, or most negation patterns. The confidence value is a normalized word-count score, not a calibrated probability.
