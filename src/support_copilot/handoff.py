from __future__ import annotations


def build_resolution_payload(context: dict[str, str]) -> dict[str, str]:
    # Intentional bug: the escalation payload is trimmed too aggressively and drops
    # the customer and conversation fields that the downstream agent still needs.
    return {
        "ticket_id": context.get("ticket_id", ""),
        "issue_summary": context.get("issue_summary", ""),
        "category": context.get("category", ""),
    }
