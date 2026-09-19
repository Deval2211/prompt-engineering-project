# Project Explanation: Custom AI Chatbot with Memory

---

## What Is This Project?

A full-stack conversational AI chatbot that remembers what you said earlier in the conversation.
It has three interfaces: a web app (browser), a terminal (command line), and a REST API.

The AI is powered by **Groq** — a cloud service that runs large language models (LLMs) at very
high speed. The model used is **LLaMA 3 (8 billion parameters)**, an open-source model made by Meta.

---

## Tech Stack

| Layer       | Technology          | Why                                              |
|-------------|---------------------|--------------------------------------------------|
| AI Provider | Groq API            | Free tier, extremely fast inference, official SDK |
| LLM Model   | llama3-8b-8192      | Open-source, capable, fits in Groq's free tier   |
| Backend     | Python + FastAPI    | Fast async web framework, auto-generates API docs |
| Frontend    | Next.js + React     | Industry standard for modern web UIs             |
| Styling     | Tailwind CSS        | Utility-first CSS, no separate stylesheet needed |
| Terminal    | Python script       | Lightweight alternative to the web app           |

---

## Project Structure

```
Custom Chatbot/
├── backend/
│   ├── app/
│   │   ├── main.py                  ← FastAPI app entry point
│   │   ├── core/
│   │   │   └── config.py            ← Loads environment variables
│   │   ├── api/routers/
│   │   │   └── chat.py              ← POST /api/chat endpoint
│   │   └── services/
│   │       └── groq_service.py      ← Groq API call + sliding window
│   ├── requirements.txt             ← Python dependencies
│   └── .env.example                 ← Environment variable template
├── frontend/
│   ├── app/
│   │   ├── page.tsx                 ← Root page (renders ChatPanel)
│   │   ├── layout.tsx               ← HTML shell, font, metadata
│   │   └── globals.css              ← Tailwind base styles
│   ├── components/chat/
│   │   └── ChatPanel.tsx            ← Entire chat UI component
│   └── lib/
│       ├── api.ts                   ← sendMessage() fetch function
│       └── types.ts                 ← TypeScript type definitions
├── terminal_chat.py                 ← Standalone terminal chatbot
├── .gitignore                       ← Prevents secrets from being committed
└── README.md                        ← Setup instructions
```

---

## Core Concept: How the Chatbot Has Memory

LLMs like LLaMA are **stateless** — they do not remember anything between requests.
Every time you send a message, you must re-send the entire conversation history so the
model has context.

This is how it works in practice:

```
Turn 1:
  You send  → [{ role: "user", content: "My name is Deval" }]
  AI replies → "Nice to meet you, Deval!"

Turn 2:
  You send  → [
    { role: "user",      content: "My name is Deval" },
    { role: "assistant", content: "Nice to meet you, Deval!" },
    { role: "user",      content: "What is my name?" }   ← new message
  ]
  AI replies → "Your name is Deval."
```

Without sending the history, the AI would have no idea what your name is.

---

## The Sliding Window Algorithm

### The Problem
Every message you send includes the full conversation history. As the conversation grows,
the history gets longer and longer. LLMs have a **context window limit** (maximum tokens
they can process at once). If you exceed it, the API throws an error.

### The Solution: FIFO Sliding Window
Keep only the most recent N messages. When the limit is exceeded, drop the oldest
**pair** (user message + assistant reply) from the front of the list.

```
MAX_HISTORY_MESSAGES = 6  (simplified example)

After 4 turns (8 messages):
  [user1, ai1, user2, ai2, user3, ai3, user4, ai4]  ← 8 messages, within limit

After 5 turns (10 messages) — OVERFLOW:
  Before pruning: [user1, ai1, user2, ai2, user3, ai3, user4, ai4, user5, ai5]
  Drop oldest pair (user1 + ai1):
  After pruning:  [user2, ai2, user3, ai3, user4, ai4, user5, ai5]  ← back to 8
```

The key rule: always drop in **pairs** (user + assistant together). If you drop only
one side, the conversation structure breaks and the AI gets confused.

### The Code (groq_service.py)

```python
def apply_sliding_window(history: list[dict]) -> list[dict]:
    max_msgs = settings.max_history_messages   # default: 20
    if len(history) <= max_msgs:
        return history                          # no pruning needed
    overflow = len(history) - max_msgs
    overflow += overflow % 2                   # round up to even (full pairs)
    return history[overflow:]                  # slice from the front
```

`overflow % 2` ensures we always remove an even number of messages (complete pairs).

---

## Backend Deep Dive

### Entry Point — main.py

```python
app = FastAPI(title="Custom AI Chatbot")

app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], ...)
app.include_router(chat_router, prefix="/api")
```

- **FastAPI** creates the web server
- **CORS middleware** allows the frontend (port 3000) to talk to the backend (port 8000)
  without being blocked by the browser's same-origin policy
- The chat router is mounted at `/api`, so the endpoint becomes `/api/chat`

---

### Configuration — config.py

```python
class Settings(BaseSettings):
    groq_api_key: str
    groq_model: str = "llama3-8b-8192"
    max_history_messages: int = 20
    cors_origins: str = "http://localhost:3000"
    model_config = {"env_file": ".env"}
```

- Uses **pydantic-settings** to automatically read from the `.env` file
- If `GROQ_API_KEY` is missing, the app refuses to start with a clear error
- All config is in one place — easy to change without touching code

---

### The Chat Endpoint — chat.py

```python
@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be empty")

    history = [h.model_dump() for h in req.history]
    history.append({"role": "user", "content": req.message.strip()})

    reply, updated_history = await asyncio.get_event_loop().run_in_executor(
        None, chat, history
    )
    return ChatResponse(reply=reply, history=[HistoryItem(**h) for h in updated_history])
```

Key decisions:
- **Input validation**: empty messages are rejected with HTTP 422 before hitting the AI
- **run_in_executor**: the Groq SDK is synchronous (blocking). FastAPI is async. Calling
  a blocking function directly inside an async endpoint would freeze the entire server.
  `run_in_executor` runs it in a thread pool so the server stays responsive.
- **Typed schemas**: `HistoryItem`, `ChatRequest`, `ChatResponse` are Pydantic models.
  FastAPI uses them to validate input and auto-generate API documentation at `/docs`.

---

### Groq Service — groq_service.py

```python
def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=settings.groq_api_key)
    return _client
```

- **Lazy initialization**: the Groq client is only created when the first request comes in,
  not at import time. This prevents the app from crashing on startup if the API key is
  missing — it fails gracefully on the first actual request instead.

```python
def chat(history: list[dict]) -> tuple[str, list[dict]]:
    windowed = apply_sliding_window(history)
    response = get_client().chat.completions.create(
        model=settings.groq_model,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + windowed,
    )
    reply = response.choices[0].message.content
    return reply, windowed + [{"role": "assistant", "content": reply}]
```

- The **system prompt** is always prepended — it tells the AI its role/personality
- Returns a **new list** (`windowed + [...]`) instead of mutating the existing one.
  This is important: mutating a list that was passed in can cause subtle bugs where
  the caller's data changes unexpectedly.

---

## Frontend Deep Dive

### State Management — ChatPanel.tsx

The component manages two separate state variables:

```typescript
const [messages, setMessages] = useState<Message[]>([]);   // what's shown on screen
const [history, setHistory] = useState<HistoryItem[]>([]);  // what's sent to the API
```

Why two? `messages` has extra UI fields like `id` (needed for React's key prop).
`history` is the clean format the API expects: just `role` and `content`.

### Send Flow

```
User types → presses Enter
  → userMsg added to messages (instant UI update)
  → sendMessage(text, history) called
  → API returns { reply, history: updatedHistory }
  → updatedHistory saved to history state (replaces old history)
  → AI reply added to messages
```

The history returned by the backend is already sliding-window-pruned, so the frontend
always has the correct trimmed version.

### Auto-scroll

```typescript
const bottomRef = useRef<HTMLDivElement>(null);

useEffect(() => {
  bottomRef.current?.scrollIntoView({ behavior: "smooth" });
}, [messages]);
```

A hidden `<div>` sits at the bottom of the message list. Every time `messages` changes,
the effect fires and smoothly scrolls it into view.

### Typing Indicator

```tsx
{loading && (
  <div className="flex gap-3 justify-start">
    <span className="animate-bounce [animation-delay:0ms]" />
    <span className="animate-bounce [animation-delay:150ms]" />
    <span className="animate-bounce [animation-delay:300ms]" />
  </div>
)}
```

Three dots with staggered bounce animation — shown while waiting for the API response.

---

## Terminal Version Deep Dive

The terminal script is a self-contained Python file that does the same thing as the
web app but runs in the command line.

```python
history: list[dict] = []

while True:
    user_input = input(f"{CYAN}You:{RESET} ").strip()

    if not user_input:          # validation guard
        continue
    if user_input == "exit":
        break
    if user_input == "reset":   # clear memory
        history = []
        continue

    history.append({"role": "user", "content": user_input})
    reply = chat(history)       # applies sliding window internally
    history.append({"role": "assistant", "content": reply})
```

ANSI escape codes (`\033[96m` etc.) add color to the terminal output without any
external library.

---

## API Contract

The single endpoint the frontend and terminal both use:

```
POST /api/chat
Content-Type: application/json

Request:
{
  "message": "What is the capital of France?",
  "history": [
    { "role": "user",      "content": "Hello" },
    { "role": "assistant", "content": "Hi! How can I help?" }
  ]
}

Response:
{
  "reply": "The capital of France is Paris.",
  "history": [
    { "role": "user",      "content": "Hello" },
    { "role": "assistant", "content": "Hi! How can I help?" },
    { "role": "user",      "content": "What is the capital of France?" },
    { "role": "assistant", "content": "The capital of France is Paris." }
  ]
}
```

The backend returns the updated history (already pruned by the sliding window) so the
frontend never has to implement the pruning logic itself.

---

## Environment Variables

```
GROQ_API_KEY=...          ← Your Groq API key (never commit this)
GROQ_MODEL=llama3-8b-8192 ← Which LLM to use
MAX_HISTORY_MESSAGES=20   ← Sliding window size
CORS_ORIGINS=http://localhost:3000
```

The `.env` file is listed in `.gitignore` so it is never committed to GitHub.
The `.env.example` file (which has no real values) is committed so other developers
know what variables they need to set.

---

## Security Considerations

1. **API key protection**: `.gitignore` excludes `.env` files. The key never touches Git.
2. **Input validation**: empty messages are rejected at the API layer before reaching Groq.
3. **CORS restriction**: only `localhost:3000` (or configured origins) can call the API.
4. **No database**: conversation history lives only in memory (frontend state). Nothing
   is persisted, so there is no risk of stored data leaks.

---

## Key Engineering Decisions & Why

| Decision | Alternative | Why This Was Chosen |
|---|---|---|
| History sent with every request | Store history server-side in DB | Simpler, stateless backend, no DB needed |
| Sliding window on backend | Sliding window on frontend | Single source of truth, frontend stays dumb |
| run_in_executor for Groq call | Async Groq client | Groq SDK is sync; this avoids blocking the event loop |
| Lazy Groq client init | Init at module level | Prevents crash on import if API key is missing |
| Return new list from sliding window | Mutate in place | Avoids unexpected side effects on caller's data |
| Two state vars (messages + history) | One combined state | Separates UI concerns from API concerns cleanly |

---

## How to Run

### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then add your GROQ_API_KEY
uvicorn app.main:app --reload --port 8000
```
API docs available at: http://localhost:8000/docs

### Frontend
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```
Open: http://localhost:3000

### Terminal
```bash
pip install groq python-dotenv
cp backend/.env.example .env   # then add your GROQ_API_KEY
python terminal_chat.py
```

---

## Interview Talking Points

- "I built a stateful chatbot on top of a stateless LLM API by managing conversation
  history on the client side and sending it with every request."

- "I implemented a sliding window algorithm to prevent token overflow — it prunes the
  oldest message pairs (always in pairs to preserve conversation structure) using FIFO."

- "The backend is async FastAPI but the Groq SDK is synchronous, so I used
  run_in_executor to offload the blocking call to a thread pool without freezing the
  event loop."

- "I separated UI state from API state in React — messages array for rendering,
  history array for the API — because they have different shapes and concerns."

- "The API key is protected by .gitignore. The .env.example file documents what
  variables are needed without exposing real values."

- "The architecture is intentionally simple: no database, no auth, no sessions.
  The backend is stateless — all memory lives in the frontend state."
