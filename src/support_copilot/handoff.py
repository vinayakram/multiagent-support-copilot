from __future__ import annotations

CONVERSATION_SUMMARY_BUDGET = 2000


def build_resolution_payload(context: dict[str, str]) -> dict[str, str]:
    """Normalize escalation context so the resolution worker stays within budget."""
    normalized_summary = _normalize_conversation_summary(
        context.get("conversation_summary", ""),
        max_chars=CONVERSATION_SUMMARY_BUDGET,
    )
    return {
        "ticket_id": context.get("ticket_id", ""),
        "customer_id": context.get("customer_id", ""),
        "account_tier": context.get("account_tier", ""),
        "issue_summary": context.get("issue_summary", ""),
        "conversation_summary": normalized_summary,
        "category": context.get("category", ""),
    }


def _normalize_conversation_summary(summary: str, *, max_chars: int) -> str:
    if not summary:
        return ""

    segments = _collect_segments(summary)
    deduped = _dedupe_segments(segments)
    normalized = " ".join(deduped)
    if len(normalized) <= max_chars:
        return normalized
    return normalized[-max_chars:]


def _collect_segments(summary: str) -> list[str]:
    segments: list[str] = []
    for raw_segment in summary.replace("\r", "\n").split("\n"):
        collapsed = " ".join(raw_segment.split())
        if collapsed:
            segments.append(collapsed)
    return segments


def _dedupe_segments(segments: list[str]) -> list[str]:
    if not segments:
        return []
    seen: set[str] = set()
    unique_reversed: list[str] = []
    for segment in reversed(segments):
        key = segment.casefold()
        if key in seen:
            continue
        seen.add(key)
        unique_reversed.append(segment)
    return list(reversed(unique_reversed))
