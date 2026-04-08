from __future__ import annotations

from support_copilot.models import SupportTicket
from support_copilot.runtime import SupportWorkflowRuntime


def test_escalated_ticket_should_preserve_customer_and_conversation_context() -> None:
    ticket = SupportTicket(
        ticket_id="sup-204",
        customer_id="cust-991",
        account_tier="enterprise",
        issue_summary="Delayed resolution after billing escalation",
        conversation_summary="Customer already shared invoice and retry details.",
        tags=["billing", "escalation"],
    )
    runtime = SupportWorkflowRuntime()

    result = runtime.process_ticket(ticket)

    assert "cust-991" in result.final_summary
    assert "Customer already shared invoice and retry details." in result.final_summary
