# AI Engineering Journey

Start date: 2026-10-26

This repository is a beginner-friendly learning path for Python, ML, LLMs, RAG, and deployment. It includes completed starter material through week 11, six portfolio projects, and a local-first flagship assistant.

## Current status

- Phase 0 setup is complete.
- Weeks 01–11 contain guided notes, scripts, exercises, and solutions.
- Month 1–6 portfolio projects are implemented, including four APIs.
- Weeks 12–24 remain curriculum placeholders because their learning goals have not yet been defined.
- The flagship assistant combines local FAQ retrieval with optional Anthropic generation.

## Repo layout

- `weeks/` – one folder per week, starting with the foundations.
- `projects/` – portfolio capstones and app projects.
- `scripts/` – verification and environment checks.
- `flagship_chat_assistant/` – local FAQ chat API and CLI client.
- `ai_services/` – optional Anthropic client shared by the assistant projects.

## Safety and honesty

- Keep API keys in `.env` only.
- Do not commit secrets.
- If a tool or service cannot be run here, mark it `UNVERIFIED`.

## Week index

- Week 01: What code actually is
- Week 02: Python basics
- Week 03: Data structures and loops
- Week 04: Files, OOP and Git
- Week 05: Jupyter and virtual environments
- Week 06: NumPy basics
- Week 07: Pandas basics
- Week 08: Applied math and EDA
- Week 09: ML fundamentals
- Week 10: Linear regression
- Week 11: Classification and trees
- Week 12–24: roadmap placeholders; topics are not specified yet

## Project list

- `projects/month1_expense_tracker/`
- `projects/month2_titanic_eda/`
- `projects/month3_titanic_api/`
- `projects/month4_sentiment_api/`
- `projects/month5_smart_reply_assistant/`
- `projects/month6_rag_faq_bot/`

## Run the projects

Install the dependencies and run the offline tests from the repository root:

```bash
python -m pip install -r requirements.txt
python -m pytest
```

Each API's README contains its start command and example request. The Titanic API needs a Kaggle Titanic training CSV. The sentiment, reply, and FAQ projects run locally without credentials.

To enable Anthropic generation for smart replies and the flagship assistant, install `anthropic` and set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in a local `.env` file. Without these values, the projects use their offline behavior. Never commit `.env`.

## Mentor guidance

Slow down when a concept does not stick. A solid Month 1 foundation makes the rest of the roadmap much easier.
