from __future__ import annotations

from .llm_client import DemoLLMClient
from .models import ResolutionOutcome, SupportTicket, TriageDecision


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
