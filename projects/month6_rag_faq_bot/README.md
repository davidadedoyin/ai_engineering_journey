# Month 6: Local FAQ RAG Bot

Retrieve answers from [`faqs.json`](faqs.json) with TF-IDF and return the matching FAQ IDs as sources. Retrieval and answers are local; no API key or network access is needed.

## Run

From the repository root:

```bash
uvicorn projects.month6_rag_faq_bot.app:app --reload
```

```bash
curl.exe -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" -d "{\"question\":\"How do I train the Titanic API?\"}"
```

Open `http://127.0.0.1:8000/docs` for the interactive API. Add or edit entries in `faqs.json` to change the knowledge base; restart the server to reload it.

## Limitations

This is lexical retrieval with extractive answers, not a generative model or a semantic embedding index. It can miss paraphrases and only knows what is in the local FAQ.
