from __future__ import annotations

from support_copilot.agents import CONVERSATION_TRUNCATION_NOTICE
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
    assert result.payload["conversation_truncated"] == "false"


def test_large_enterprise_escalation_payload_should_trim_and_flag_summary() -> None:
    long_summary = " | ".join(f"exchange-{idx:03d}" for idx in range(600))
    runtime = SupportWorkflowRuntime()
    ticket = SupportTicket(
        ticket_id="sup-205",
        customer_id="cust-ep-1001",
        account_tier="enterprise",
        issue_summary="Multiple hops across enterprise routing backlog",
        conversation_summary=long_summary,
        tags=["enterprise", "routing"],
    )

    result = runtime.process_ticket(ticket)

    assert result.payload["conversation_truncated"] == "true"
    assert CONVERSATION_TRUNCATION_NOTICE in result.payload["conversation_summary"]
    assert "exchange-599" in result.payload["conversation_summary"]
    assert "exchange-000" not in result.payload["conversation_summary"]
    assert len(result.payload["conversation_summary"]) < len(long_summary)
    assert CONVERSATION_TRUNCATION_NOTICE in result.final_summary
