from __future__ import annotations

from .models import ResolutionOutcome, SupportTicket, TriageDecision


class TriageAgent:
    def classify(self, ticket: SupportTicket) -> TriageDecision:
        escalation_required = "escalation" in ticket.tags or "billing" in ticket.tags
        category = "priority-support" if escalation_required else "general-support"
        return TriageDecision(category=category, escalation_required=escalation_required)


class ConversationAgent:
    def build_context(self, ticket: SupportTicket, triage: TriageDecision) -> dict[str, str]:
        return {
            "ticket_id": ticket.ticket_id,
            "customer_id": ticket.customer_id,
            "account_tier": ticket.account_tier,
            "issue_summary": ticket.issue_summary,
            "conversation_summary": ticket.conversation_summary,
            "category": triage.category,
        }


class ResolutionAgent:
    def resolve(self, payload: dict[str, str]) -> ResolutionOutcome:
        customer_id = payload.get("customer_id", "missing-customer")
        summary = payload.get("conversation_summary", "missing-conversation")
        return ResolutionOutcome(
            status="resolved",
            final_summary=f"customer={customer_id}; conversation={summary}",
            payload=payload,
        )
