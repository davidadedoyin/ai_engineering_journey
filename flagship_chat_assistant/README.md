# Flagship Chat Assistant

The flagship app combines local FAQ retrieval, source IDs, and optional Anthropic answer generation. It works offline by returning the best matching FAQ answer.

## Run the API and CLI

From the repository root:

```bash
uvicorn flagship_chat_assistant.app:app --reload
```

In another terminal:

```bash
python flagship_chat_assistant/client.py "How do I train the Titanic API?"
```

The API is also available at `http://127.0.0.1:8000/docs`.

## Enable Anthropic

Install the optional SDK with `python -m pip install anthropic`. Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in the repository's ignored `.env` file, then restart the API. The assistant passes retrieved FAQ text to the model and asks it to answer only from that context.

## Limitations

The offline response is extractive and limited to the FAQ. Anthropic answers may still be wrong; verify important information and never expose secrets in prompts.
