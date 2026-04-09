from __future__ import annotations

from support_copilot.agents import CONVERSATION_SUMMARY_LIMITS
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
    assert result.payload["overflow_metadata"]["overflow"] is False


def test_enterprise_overflow_context_is_trimmed_once_threshold_exceeded() -> None:
    overflow_limit = CONVERSATION_SUMMARY_LIMITS["enterprise"]
    long_summary = "A" * (overflow_limit + 100)
    ticket = SupportTicket(
        ticket_id="sup-900",
        customer_id="cust-oversized",
        account_tier="enterprise",
        issue_summary="Enterprise outage affecting escalations",
        conversation_summary=long_summary,
        tags=["enterprise", "priority"],
    )
    runtime = SupportWorkflowRuntime()

    result = runtime.process_ticket(ticket)

    assert len(result.payload["conversation_summary"]) == overflow_limit
    assert result.payload["conversation_summary"] == long_summary[:overflow_limit]
    assert result.payload["overflow_metadata"]["overflow"] is True
    assert result.payload["overflow_metadata"]["trimmed_fields"] == ["conversation_summary"]
