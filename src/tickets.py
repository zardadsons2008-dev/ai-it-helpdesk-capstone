import json
from pathlib import Path
from typing import Dict, Optional

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "ticket_drafts.json"


class TicketStore:
    def __init__(self) -> None:
        self.tickets: Dict[str, dict] = {}
        self.reset()

    def reset(self) -> None:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        self.tickets = {item["id"]: dict(item) for item in raw}
        self._counter = 107

    def create_draft(self, category: str, summary: str, asset_id: Optional[str] = None) -> dict:
        ticket_id = f"TKT-{self._counter}"
        self._counter += 1
        priority = "P2" if category == "account_access" else "P3"
        draft = {
            "id": ticket_id,
            "category": category,
            "summary": summary,
            "details": "Auto-generated draft from /ask endpoint.",
            "asset_id": asset_id,
            "priority": priority,
            "status": "draft",
        }
        self.tickets[ticket_id] = draft
        return draft

    def get(self, ticket_id: str) -> Optional[dict]:
        return self.tickets.get(ticket_id)

    def approve(self, ticket_id: str) -> dict:
        ticket = self.tickets.get(ticket_id)
        if not ticket:
            raise KeyError("NOT_FOUND")
        if ticket["status"] == "approved":
            raise ValueError("ALREADY_APPROVED")
        if ticket["status"] == "cancelled":
            raise ValueError("ALREADY_CANCELLED")
        ticket["status"] = "approved"
        return ticket

    def cancel(self, ticket_id: str) -> dict:
        ticket = self.tickets.get(ticket_id)
        if not ticket:
            raise KeyError("NOT_FOUND")
        if ticket["status"] == "cancelled":
            raise ValueError("ALREADY_CANCELLED")
        ticket["status"] = "cancelled"
        return ticket


ticket_store = TicketStore()
