# Luxury Travel Consultant AI

A production-ready portfolio project showcasing advanced prompt engineering, local LLM integration with Ollama, and a luxury travel brand experience.

## Highlights

- System prompt, persona, business rules, and knowledge boundaries editors
- Few-shot example manager with categories
- Prompt security testing and evaluation dashboard
- Local LLM chat with streaming responses (Ollama + Gemma)
- Conversation storage with evaluation results

## Architecture

```mermaid
graph TD
  UI[Next.js Admin + Chat UI] -->|REST + Stream| API[FastAPI Backend]
  API -->|Prompt Engine| PE[Prompt Assembly]
  API -->|Async| OLLAMA[Ollama Local LLM]
  API --> DB[(SQLite Database)]
  PE --> OLLAMA
```

## Quickstart (Local)

1. Install and run Ollama
2. Pull the model: `ollama pull gemma:2b`
3. Backend
   - `cd backend`
   - `python -m venv .venv && source .venv/bin/activate`
   - `pip install -r requirements.txt`
   - `cp .env.example .env`
   - `uvicorn app.main:app --reload --port 8000`
4. Frontend
   - `cd frontend`
   - `npm install`
   - `cp .env.example .env.local`
   - `npm run dev`

Open `http://localhost:3000`.

## Docker Compose

1. `cp .env.example .env`
2. `docker compose up --build`
3. Pull model inside the Ollama container:
   - `docker compose exec ollama ollama pull gemma:2b`

## Key Endpoints

- `POST /api/chat` and `POST /api/chat/stream`
- `GET /api/prompts` and `PUT /api/prompts`
- `GET /api/examples`
- `GET /api/evaluations`
- `GET /api/security/attacks` and `POST /api/security/run`
- `GET /api/conversations`

## Docs

- Architecture: docs/ARCHITECTURE.md
- Deployment: docs/DEPLOYMENT.md
- Testing: docs/TESTING.md
