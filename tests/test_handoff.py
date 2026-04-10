from __future__ import annotations

from support_copilot.handoff import CONVERSATION_SUMMARY_BUDGET, build_resolution_payload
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


def test_resolution_payload_trims_and_preserves_latest_segments() -> None:
    summary_lines = [f"Escalation note {index}" for index in range(200)]
    oversized_summary = "\n".join(summary_lines + ["Escalation note 199", "Escalation note 150"])
    context = {
        "ticket_id": "sup-oom",
        "customer_id": "cust-heavy",
        "account_tier": "enterprise",
        "issue_summary": "Large escalation context",
        "conversation_summary": oversized_summary,
        "category": "priority-support",
    }

    payload = build_resolution_payload(context)

    assert payload["customer_id"] == "cust-heavy"
    assert len(payload["conversation_summary"]) <= CONVERSATION_SUMMARY_BUDGET
    assert "Escalation note 199" in payload["conversation_summary"]
    assert "Escalation note 0" not in payload["conversation_summary"]
