from __future__ import annotations


def build_resolution_payload(context: dict[str, str]) -> dict[str, str]:
    payload = {
        "ticket_id": context.get("ticket_id", ""),
        "customer_id": context.get("customer_id", ""),
        "account_tier": context.get("account_tier", ""),
        "issue_summary": context.get("issue_summary", ""),
        "conversation_summary": context.get("conversation_summary", ""),
        "category": context.get("category", ""),
    }
    if "conversation_truncated" in context:
        payload["conversation_truncated"] = context["conversation_truncated"]
    return payload
