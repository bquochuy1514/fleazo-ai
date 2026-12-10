# Fleazo AI

AI service for **Fleazo** — a secondhand marketplace for Vietnamese university students. A Python/FastAPI microservice called internally by `fleazo-backend`, never exposed directly to the frontend.

> Backend: [`fleazo-backend`](https://github.com/bquochuy1514/fleazo-backend) · Frontend: [`fleazo-frontend`](https://github.com/bquochuy1514/fleazo-frontend)

## Tech Stack

| Layer     | Technology                                                                      |
| --------- | ------------------------------------------------------------------------------- |
| Framework | FastAPI + Uvicorn                                                               |
| LLM       | Gemini (`google-genai` SDK), with multi-API-key fallback                        |
| Auth      | Shared-secret header (`X-Internal-Api-Key`) from the backend, no public traffic |
| Config    | pydantic-settings (`.env`)                                                      |

## Core Features

- **AI-assisted listing creation** — `POST /listing-assistant/suggest`. Given a seller's uploaded photos, Gemini drafts a title, description and category. Capped to the first 3 images per call (cost/latency guard) regardless of how many the seller uploaded.
- **LLM shopping chatbot** — `POST /chatbot/message`. A Gemini-powered assistant that can call a `search_listings` function against real listings (via `fleazo-backend`) instead of inventing results, and answers how-to/policy questions grounded on a small hand-written doc set (`app/data/help_docs.py`) stuffed into the system prompt — no retrieval step, so that list is kept short on purpose.
- **Gemini API key fallback** — `app/clients/gemini_client.py` rotates through a pool of API keys (`GEMINI_API_KEY` + `GEMINI_API_KEYS`) and retries on HTTP 429 (free-tier quota exceeded), so one exhausted key doesn't take the whole service down. On HTTP 503 (model overloaded) it moves on to the next model in `GEMINI_MODEL` + `GEMINI_FALLBACK_MODELS`.
- **Live-fetched context, not hardcoded** — membership plan pricing/limits and province names used in prompts/tool schemas are fetched from `fleazo-backend` at request time (`app/clients/backend_client.py`), so they can't go stale.
- `GET /health` — used as the Fly.io health check.

Not implemented yet: `quality-score` (see `app/routers/quality_score.py`) is a stub — an LLM+RAG condition-confidence scoring idea blocked on thesis-direction confirmation, not a working feature.

## Prerequisites

- Python >= 3.11
- A running `fleazo-backend` instance (for provinces/membership data and as the only allowed caller)

## Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/bquochuy1514/fleazo-ai.git
cd fleazo-ai

# 2. Create a virtualenv and install dependencies
python -m venv venv
venv\Scripts\activate   # or: source venv/bin/activate on macOS/Linux
pip install -r requirements.txt

# 3. Copy env file and fill in values
cp .env.example .env

# 4. Start the dev server (auto-reload)
uvicorn app.main:app --reload
```

Interactive API docs at `http://localhost:8000/docs` while running.

## Project Structure

```
app/
├── routers/               # FastAPI route handlers (thin — auth + delegate to services)
│   ├── chatbot.py
│   ├── listing_assistant.py
│   └── quality_score.py   # stub, not implemented
├── services/               # Business logic
│   ├── chatbot_service.py
│   └── listing_assistant_service.py
├── clients/
│   ├── gemini_client.py    # Gemini wrapper + multi-key fallback on 429, model fallback on 503
│   └── backend_client.py   # Calls fleazo-backend for live data (provinces, plans, search)
├── data/
│   └── help_docs.py        # Hand-kept chatbot knowledge base, mirrors real frontend pages
├── schemas/                 # Pydantic request/response models
├── core/
│   ├── config.py            # Settings (env vars)
│   └── security.py          # Shared-secret header auth
└── main.py
```

## Environment Variables

See [`.env.example`](.env.example) for the full list with comments. Summary:

```env
APP_ENV=development
CORS_ORIGINS=["http://localhost:3000"]

# Must match fleazo-backend's FLEAZO_AI_INTERNAL_API_KEY exactly.
BACKEND_BASE_URL=http://localhost:8080
BACKEND_INTERNAL_API_KEY=

GEMINI_API_KEY=
# Optional extra keys, comma-separated — tried in order after
# GEMINI_API_KEY on a 429 (free-tier quota exceeded).
GEMINI_API_KEYS=
GEMINI_MODEL=gemini-3.5-flash
# Optional fallback models, comma-separated — tried in order when the model
# above answers 503 (overloaded / high demand).
GEMINI_FALLBACK_MODELS=gemini-3.5-flash-lite
```

## Deployment

Deployed to [Render](https://render.com) (free tier, Python runtime — no Dockerfile needed).

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Env vars: same as [Environment Variables](#environment-variables) above, set in Render's dashboard.
- `GET /health` doubles as Render's health check.

Free tier sleeps after 15 minutes of no traffic — the first request after that takes ~30-50s to wake up.

## License

MIT
