from __future__ import annotations

from typing import Any

REQUIRED_CONTEXT_FIELDS = (
    "ticket_id",
    "customer_id",
    "account_tier",
    "issue_summary",
    "conversation_summary",
    "category",
)


def build_resolution_payload(
    context: dict[str, str], overflow_metadata: dict[str, Any] | None = None
) -> dict[str, Any]:
    payload: dict[str, Any] = {field: context.get(field, "") for field in REQUIRED_CONTEXT_FIELDS}
    if overflow_metadata is not None:
        payload["overflow_metadata"] = overflow_metadata
    return payload
