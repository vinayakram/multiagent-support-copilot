from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SupportTicket:
    ticket_id: str
    customer_id: str
    account_tier: str
    issue_summary: str
    conversation_summary: str
    tags: list[str] = field(default_factory=list)


@dataclass
class TriageDecision:
    category: str
    escalation_required: bool


@dataclass
class ResolutionOutcome:
    status: str
    final_summary: str
    payload: dict[str, Any]
