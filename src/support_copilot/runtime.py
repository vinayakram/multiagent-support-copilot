from __future__ import annotations

from .agents import ConversationAgent, ResolutionAgent, TriageAgent
from .handoff import build_resolution_payload
from .models import ResolutionOutcome, SupportTicket


class SupportWorkflowRuntime:
    def __init__(
        self,
        triage: TriageAgent | None = None,
        conversation: ConversationAgent | None = None,
        resolution: ResolutionAgent | None = None,
    ) -> None:
        self.triage = triage or TriageAgent()
        self.conversation = conversation or ConversationAgent()
        self.resolution = resolution or ResolutionAgent()

    def process_ticket(self, ticket: SupportTicket) -> ResolutionOutcome:
        triage = self.triage.classify(ticket)
        context = self.conversation.build_context(ticket, triage)
        payload = build_resolution_payload(context)
        return self.resolution.resolve(payload)
