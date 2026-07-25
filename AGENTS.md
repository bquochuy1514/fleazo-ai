# Fleazo AI Service — AGENTS.md

> **Repo:** `fleazo-ai` — Python FastAPI, the AI microservice for Fleazo.
> Backend lives in `fleazo-backend` (NestJS), frontend in `fleazo-frontend`.
> See `fleazo-backend/AGENTS.md` for the full product context (marketplace
> model, monetization, thesis status) — this file only covers what's specific
> to the AI service.

## Status

Listing Assistant is implemented as a standalone, testable endpoint (see
below). Quality Score and Chatbot routers are still stubs with no logic.
Nothing here is wired into `fleazo-backend`'s actual product-creation flow
yet — that integration (calling this service from `fleazo-backend`, deciding
service-to-service auth) is a separate, not-yet-started step.

## Three planned AI touchpoints

1. **Quality Score (VN-CondScore)** — `routers/quality_score.py`. LLM + RAG
   condition-confidence scoring: retrieves reference listings from the same
   category that already ended (`SOLD`/`EXPIRED`) in `fleazo-backend`, feeds
   them + the new listing's images/description to a multimodal LLM, returns a
   score and a `missingInfo` list. This is the thesis novelty argument — see
   `fleazo-backend/THESIS-NOVELTY.md`. Blocked on GVHD approval of the
   direction and on a real-data benchmarking plan (no synthetic self-labeled
   data — see that file for why).
2. **AI Chatbot** — `routers/chatbot.py`. Function-calling: user describes
   what they want in natural language, the LLM calls back into
   `fleazo-backend`'s plain product search (not a recommendation engine) and
   returns real listings.
3. **AI Listing Assistant** — `routers/listing_assistant.py`. Seller uploads
   images before writing any text, clicks an explicit "Gợi ý bằng AI" button
   (not automatic on every image change — avoids uncontrolled LLM call costs).
   Multimodal LLM reads the images + the real leaf-category list (fetched live
   from `fleazo-backend GET /categories`, passed in explicitly — never let the
   model invent category names; `categoryId` in the response schema is
   constrained via a dynamic `Literal[...]` built from the real ids, so the
   model structurally cannot return an id outside that set) and returns a
   suggested `title`, `description`, `categoryId`. No `condition` suggestion —
   deliberately dropped, seller fills that in themselves. Purely a form-prefill
   suggestion — the seller must review/edit and submit themselves, nothing
   auto-publishes. Doesn't replace Quality Score: images alone can miss real
   condition issues (hidden defects), so a listing scored well by Quality
   Score still applies even when its text originated from this assistant.

   Status: implemented as a standalone endpoint (`POST /listing-assistant/suggest`,
   multipart image upload, not yet wired into `fleazo-backend`'s create-listing
   flow — that's a separate step). Test via `/docs` after setting `GEMINI_API_KEY`
   in `.env` (with `fleazo-backend` running, so category fetch succeeds).

## Open architecture decisions — not yet made

Don't hardcode around these; revisit when actually implementing a feature:

- **LLM provider** — OpenAI vs Gemini vs other. Multimodal (image + Vietnamese
  text) support is a hard requirement for all three features.
- **Service-to-service auth with `fleazo-backend`** — shared secret header vs
  signed JWT vs network-level trust (same docker-compose network). Placeholder
  `BACKEND_INTERNAL_API_KEY` exists in config but nothing validates it yet.
- **Data access for Quality Score retrieval** — does `fleazo-ai` query
  Postgres directly (read replica?) or call back into `fleazo-backend` REST
  endpoints for reference listings? Leaning toward the latter to keep
  `fleazo-backend` as the single source of truth, but not decided.

## Tech Stack

- Framework: FastAPI
- Config: `pydantic-settings` (`app/core/config.py`, loads `.env`, mirrors
  `fleazo-backend`'s typed `ConfigService` pattern — never read `os.environ`
  directly in route/service code)
- Server: uvicorn

## Project Structure

```
app/
├── main.py           # creates FastAPI app, CORS, includes routers
├── core/
│   └── config.py      # pydantic-settings, typed .env access
├── routers/            # one file per feature, thin — just request/response wiring
│   ├── quality_score.py       # TODO — not implemented
│   ├── chatbot.py               # TODO — not implemented
│   └── listing_assistant.py       # POST /listing-assistant/suggest
├── services/
│   └── listing_assistant_service.py   # prompt building, category-id constraint, calls gemini_client
├── schemas/
│   ├── category.py       # LeafCategory
│   └── listing_assistant.py   # ListingSuggestion (title, description, categoryId)
└── clients/
    ├── gemini_client.py     # shared Gemini client + generate_structured() helper
    └── backend_client.py     # fetch_leaf_categories() — GET fleazo-backend /categories
```

- Routers stay thin: validate input, call a service, return the result — no
  LLM calls directly inside a router function.
- One service module per feature, matching the router split above.

## Environment

- Python 3.13, `venv/` at repo root (gitignored)
- `requirements.txt` must stay UTF-8 — `pip freeze` on Windows PowerShell
  defaults to UTF-16LE when redirected with `>`; if regenerating, verify with
  `file requirements.txt` before committing (must say "ASCII text" or
  "UTF-8 text", not "UTF-16").
- Copy `.env.example` to `.env` for local dev; `.env` is gitignored.

## Commit Convention

Same as `fleazo-backend` — [Conventional Commits](https://www.conventionalcommits.org/),
English, imperative, no trailing period:

```
feat(quality-score): add RAG retrieval for same-category reference listings
```

Scopes: `quality-score`, `chatbot`, `listing-assistant`, `config`.
