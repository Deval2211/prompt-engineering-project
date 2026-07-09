# Custom AI Chatbot with Memory

A stateful conversational AI chatbot with sliding window memory, powered by Groq API (llama3-8b).

## Features

- In-memory conversation history with sliding window (FIFO pruning)
- FastAPI backend + Next.js frontend
- Terminal version with colored output
- Input validation guard (blocks empty messages)

## Quickstart

### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`

### Terminal
```bash
pip install groq python-dotenv
cp backend/.env.example .env   # add your GROQ_API_KEY
python terminal_chat.py
```

## Sliding Window

The chatbot keeps only the last `MAX_HISTORY_MESSAGES` (default: 20) messages in memory.
When the limit is exceeded, the oldest message **pairs** (user + assistant) are dropped from the front — this is FIFO pruning. This prevents token overflow while keeping the most recent context.

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | required | Your Groq API key |
| `GROQ_MODEL` | `llama3-8b-8192` | Groq model to use |
| `MAX_HISTORY_MESSAGES` | `20` | Sliding window size |
