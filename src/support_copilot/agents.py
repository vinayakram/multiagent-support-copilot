from __future__ import annotations

from .llm_client import DemoLLMClient
from .models import ResolutionOutcome, SupportTicket, TriageDecision

CONVERSATION_BUDGET_BY_TIER = {
    "enterprise": 2800,
    "premium": 1800,
    "business": 1400,
}
DEFAULT_CONVERSATION_BUDGET = 1000
CONVERSATION_TRUNCATION_NOTICE = "[conversation trimmed]"


def _conversation_budget_for_tier(account_tier: str | None) -> int:
    tier = (account_tier or "").lower()
    return CONVERSATION_BUDGET_BY_TIER.get(tier, DEFAULT_CONVERSATION_BUDGET)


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
        bounded_summary, truncated_before = self._limit_conversation_summary(
            ticket.conversation_summary,
            ticket.account_tier,
        )
        prompt = (
            "Prepare a support conversation context for escalation.\n"
            f"customer_id={ticket.customer_id}\n"
            f"issue_summary={ticket.issue_summary}\n"
            f"conversation_summary={bounded_summary}\n"
            f"category={triage.category}"
        )
        response = self.llm.complete(task="conversation_context", prompt=prompt)
        limited_summary, truncated_after = self._limit_conversation_summary(
            response["conversation_summary"],
            ticket.account_tier,
        )
        truncated = truncated_before or truncated_after
        return {
            "ticket_id": ticket.ticket_id,
            "customer_id": response["customer_id"],
            "account_tier": ticket.account_tier,
            "issue_summary": response["issue_summary"],
            "conversation_summary": limited_summary,
            "category": response["category"],
            "conversation_truncated": "true" if truncated else "false",
        }

    def _limit_conversation_summary(self, summary: str, account_tier: str) -> tuple[str, bool]:
        if not summary:
            return "", False

        budget = _conversation_budget_for_tier(account_tier)
        if len(summary) <= budget:
            return summary, False

        retained_budget = max(0, budget - len(CONVERSATION_TRUNCATION_NOTICE) - 1)
        if retained_budget <= 0:
            return CONVERSATION_TRUNCATION_NOTICE, True

        trimmed = summary[-retained_budget:]
        return f"{trimmed} {CONVERSATION_TRUNCATION_NOTICE}", True


class ResolutionAgent:
    def __init__(self, llm: DemoLLMClient | None = None) -> None:
        self.llm = llm or DemoLLMClient()

    def resolve(self, payload: dict[str, str]) -> ResolutionOutcome:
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
