from __future__ import annotations

from typing import Any

from .llm_client import DemoLLMClient
from .models import ResolutionOutcome, SupportTicket, TriageDecision


CONVERSATION_SUMMARY_LIMITS = {
    "enterprise": 1600,
    "midmarket": 1000,
    "default": 600,
}


def detect_context_overflow(
    context: dict[str, str], *, summary_limits: dict[str, int] | None = None
) -> tuple[dict[str, str], dict[str, Any]]:
    """Return a bounded context snapshot plus overflow metadata.

    The helper intentionally lives outside ConversationAgent so that overflow handling
    can evolve without changing LLM prompts.
    """

    normalized_limits = {key.lower(): value for key, value in CONVERSATION_SUMMARY_LIMITS.items()}
    if summary_limits:
        normalized_limits.update({key.lower(): value for key, value in summary_limits.items()})

    tier = (context.get("account_tier") or "default").lower()
    limit = normalized_limits.get(tier, normalized_limits["default"])

    trimmed_context = dict(context)
    summary = trimmed_context.get("conversation_summary") or ""
    overflow = len(summary) > limit

    metadata: dict[str, Any] = {
        "overflow": overflow,
        "threshold": limit,
    }

    if overflow:
        trimmed_context["conversation_summary"] = summary[:limit]
        metadata["trimmed_fields"] = ["conversation_summary"]
        metadata["original_lengths"] = {"conversation_summary": len(summary)}

    return trimmed_context, metadata


class TriageAgent:
    def __init__(self, llm: DemoLLMClient | None = None) -> None:
        self.llm = llm or DemoLLMClient()

    def classify(self, ticket: SupportTicket) -> TriageDecision:
        prompt = (
            "Classify the incoming support ticket.\n"
            f"tags={','.join(ticket.tags)}\n"
            f"issue_summary={ticket.issue_summary}"
        )
        response = self.llm.complete(task="triage_classification", prompt=prompt)
        return TriageDecision(
            category=response["category"],
            escalation_required=response["escalation_required"],
        )


class ConversationAgent:
    def __init__(self, llm: DemoLLMClient | None = None) -> None:
        self.llm = llm or DemoLLMClient()

    def build_context(self, ticket: SupportTicket, triage: TriageDecision) -> dict[str, str]:
        prompt = (
            "Prepare a support conversation context for escalation.\n"
            f"customer_id={ticket.customer_id}\n"
            f"issue_summary={ticket.issue_summary}\n"
            f"conversation_summary={ticket.conversation_summary}\n"
            f"category={triage.category}"
        )
        response = self.llm.complete(task="conversation_context", prompt=prompt)
        return {
            "ticket_id": ticket.ticket_id,
            "customer_id": response["customer_id"],
            "account_tier": ticket.account_tier,
            "issue_summary": response["issue_summary"],
            "conversation_summary": response["conversation_summary"],
            "category": response["category"],
        }


class ResolutionAgent:
    def __init__(self, llm: DemoLLMClient | None = None) -> None:
        self.llm = llm or DemoLLMClient()

    def resolve(self, payload: dict[str, Any]) -> ResolutionOutcome:
        prompt = (
            "Resolve the support escalation.\n"
            f"customer_id={payload.get('customer_id', 'missing-customer')}\n"
            f"conversation_summary={payload.get('conversation_summary', 'missing-conversation')}\n"
            f"issue_summary={payload.get('issue_summary', '')}"
        )
        response = self.llm.complete(task="resolution_summary", prompt=prompt)
        return ResolutionOutcome(
            status="resolved",
            final_summary=response["final_summary"],
            payload=payload,
        )
