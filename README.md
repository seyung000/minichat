# SimsimiChat

## 1. What Is This?

SimsimiChat is a chatbot that connects to the [Simsimi API](https://simsimi.com) and gives it a persistent memory. Out of the box, Simsimi has no context between messages. This project fixes that: every exchange is stored as a vector embedding in ChromaDB, and the most semantically relevant past turns are retrieved and prepended to each new message before it is sent to Simsimi — all without an LLM.

**Stack:** FastAPI · ChromaDB · sentence-transformers · Next.js

---

## 2. System Architecture

```
[Browser: Next.js :3000]
         │ POST /chat { message }
         ▼
[FastAPI Backend :8000]
         │
         ├─ memory.search()   ← ChromaDB (vector similarity)
         │       ↓ top-k past exchanges
         ├─ _build_utext()    ← context + user input ≤ 256 chars
         │
         └─ Simsimi API  →  reply
                 │
         memory.save()       → ChromaDB (persistent file)
```

Language is auto-detected per message via `lingua-language-detector` and stored alongside each exchange.

---

## 3. Source Code Explained

### Project Structure

```
simsimichat/
├── backend/
│   ├── main.py          # FastAPI app — single POST /chat endpoint
│   ├── memory.py        # ChromaDB read/write
│   └── sample_chat.py   # Simsimi API call + context logic; doubles as CLI
├── frontend/
│   └── app/
│       ├── layout.tsx
│       └── page.tsx     # Chat UI
├── .env
└── requirements.txt
```

### Key Functions

**`memory.save()` — [`backend/memory.py:26`](backend/memory.py#L26)**

Stores one exchange (user turn + Simsimi reply) as a single ChromaDB document. The document text is `"{user_text} {simsimi_text}"` so the embedding captures both sides for retrieval. Metadata keeps the original texts and timestamp separate for later formatting.

**`memory.search()` — [`backend/memory.py:42`](backend/memory.py#L42)**

Given the current user input, returns the top-k most semantically similar past exchanges using cosine similarity over `all-MiniLM-L6-v2` embeddings. Results are re-sorted chronologically so context reads naturally.

**`_build_utext()` — [`backend/sample_chat.py:28`](backend/sample_chat.py#L28)**

Assembles the final string sent to Simsimi within the 256-character limit. It fills as much past context as fits, then appends the current user input. If the user input alone exceeds 256 chars it is truncated.

---

## 4. Getting Started (For Team Members)

### Prerequisites

- Python 3.10+
- Node.js 18+
- A Simsimi API key → set as `X_API_KEY` in `.env`

```
# .env
X_API_KEY=your_simsimi_api_key_here
```

### Setup

**Backend**

```bash
# From project root
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

> The first run downloads the `all-MiniLM-L6-v2` embedding model (~80 MB). This only happens once.

**Frontend**

```bash
cd frontend
npm install
```

### How to Test It

Run both processes in separate terminals:

```bash
# Terminal 1 — backend (project root)
uvicorn backend.main:app --reload

# Terminal 2 — frontend
cd frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) and start chatting. Chat history is saved to `./chroma_db/` and persists across restarts.

To test the backend only (CLI mode):

```bash
python -m backend.sample_chat
```

### Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `ValueError: X_API_KEY not set` | Missing `.env` file | Create `.env` with `X_API_KEY=...` in project root |
| `No solution found … request` | Typo in `requirements.txt` | Package is `requests`, not `request` |
| Frontend shows <br>`(오류가 발생했습니다)` | Backend not running or CORS mismatch | Make sure `uvicorn` is running on port 8000 |
| First message is slow | Embedding model downloading | Wait ~30s on first ever run |
| `collection.count()` returns 0 after restart | Normal — ChromaDB loaded fresh | Data is in `./chroma_db/`; check the folder exists |