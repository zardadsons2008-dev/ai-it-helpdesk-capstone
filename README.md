# AI-Powered IT Helpdesk Assistant (Capstone Project)

Devatrix Applied AI & Agent Engineering Capstone Project (Weeks 4–6).
Built with **FastAPI**, **Pydantic**, **RAG** (keyword overlap retrieval over fictional IT policies), and **pytest**.

## Project Structure
- `data/` — Fictional IT policy markdown files & 6 synthetic ticket drafts (`ticket_drafts.json`)
- `src/` — FastAPI application (`main.py`), Pydantic schemas (`schemas.py`), RAG retrieval (`rag.py`), mock LLM (`llm.py`), and ticket store (`tickets.py`)
- `tests/` — Automated API tests (`test_api.py`)
- `.env.example` — Environment variable template (`DEMO_ACCESS_TOKEN`)

## Setup & Run
```bash
pip install -r requirements.txt
uvicorn src.main:app --reload
```
Open `http://127.0.0.1:8000/docs` to test endpoints interactively.

## Run Tests
```bash
pytest
```

## Endpoints
- `GET /health` — Health check
- `POST /ask` — Ask an IT policy question (returns grounded answer, source references, and optional ticket draft ID)
- `POST /tickets/{ticket_id}/approve` — Approve a ticket draft once (requires `Authorization: Bearer demo-token-123`)
- `POST /tickets/{ticket_id}/cancel` — Cancel a ticket draft (requires `Authorization: Bearer demo-token-123`)
