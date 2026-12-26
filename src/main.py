import os
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, status

from src.llm import generate_mock_answer
from src.rag import retrieve_relevant_policies
from src.schemas import AskRequest, AskResponse, TicketActionResponse
from src.tickets import ticket_store

DEMO_TOKEN = os.getenv("DEMO_ACCESS_TOKEN", "demo-token-123")

app = FastAPI(
    title="AI-Powered IT Helpdesk Assistant",
    version="0.1.0",
    description="Capstone Week 4: RAG policy Q&A and bounded ticket draft workflow.",
)


def verify_demo_token(
    authorization: Optional[str] = Header(None),
    x_api_key: Optional[str] = Header(None),
) -> None:
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()
    elif x_api_key:
        token = x_api_key.strip()

    if token != DEMO_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing demo access token.",
        )


def _detect_support_category(question: str) -> Optional[str]:
    q = question.lower()
    if any(k in q for k in ("password", "reset", "lockout", "mfa", "login", "account")):
        return "account_access"
    if any(k in q for k in ("install", "software", "license", "figma", "notion")):
        return "software_requests"
    if any(k in q for k in ("laptop", "battery", "keyboard", "screen", "device", "hardware", "asset")):
        return "device_support"
    return None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be blank.")

    if "simulate_timeout" in question.lower():
        raise HTTPException(status_code=504, detail="Model request timed out.")
    if "simulate_model_error" in question.lower():
        raise HTTPException(status_code=500, detail="Model provider call failed.")

    policies = retrieve_relevant_policies(question)
    answer = generate_mock_answer(question, policies)
    sources = [name for name, _ in policies]

    ticket_draft_id = None
    category = _detect_support_category(question)
    if category and any(w in question.lower() for w in ("need", "request", "reset", "install", "broken", "issue", "draft")):
        draft = ticket_store.create_draft(
            category=category,
            summary=question[:120],
            asset_id=payload.asset_id,
        )
        ticket_draft_id = draft["id"]

    return AskResponse(
        answer=answer,
        source_references=sources,
        ticket_draft_id=ticket_draft_id,
    )


@app.post("/tickets/{ticket_id}/approve", response_model=TicketActionResponse, dependencies=[Depends(verify_demo_token)])
def approve_ticket(ticket_id: str) -> TicketActionResponse:
    try:
        ticket = ticket_store.approve(ticket_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Ticket draft not found.")
    except ValueError as exc:
        if str(exc) == "ALREADY_APPROVED":
            raise HTTPException(status_code=409, detail="Ticket has already been approved.")
        raise HTTPException(status_code=400, detail="Ticket cannot be approved.")

    return TicketActionResponse(
        ticket_id=ticket["id"],
        status=ticket["status"],
        message="Ticket draft approved once.",
    )


@app.post("/tickets/{ticket_id}/cancel", response_model=TicketActionResponse, dependencies=[Depends(verify_demo_token)])
def cancel_ticket(ticket_id: str) -> TicketActionResponse:
    try:
        ticket = ticket_store.cancel(ticket_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Ticket draft not found.")
    except ValueError:
        raise HTTPException(status_code=409, detail="Ticket is already cancelled.")

    return TicketActionResponse(
        ticket_id=ticket["id"],
        status=ticket["status"],
        message="Ticket draft cancelled.",
    )
