from __future__ import annotations


class DemoLLMClient:
    """Minimal deterministic LLM wrapper for demo-time agent orchestration."""

    def complete(self, *, task: str, prompt: str) -> dict[str, str | bool]:
        prompt_lower = prompt.lower()

        if task == "triage_classification":
            escalation_required = "billing" in prompt_lower or "escalation" in prompt_lower
            category = "priority-support" if escalation_required else "general-support"
            return {
                "category": category,
                "escalation_required": escalation_required,
            }

        if task == "conversation_context":
            return {
                "customer_id": _extract_value(prompt, "customer_id"),
                "issue_summary": _extract_value(prompt, "issue_summary"),
                "conversation_summary": _extract_value(prompt, "conversation_summary"),
                "category": _extract_value(prompt, "category"),
            }

        if task == "resolution_summary":
            customer_id = _extract_value(prompt, "customer_id") or "missing-customer"
            conversation_summary = _extract_value(prompt, "conversation_summary") or "missing-conversation"
            return {
                "final_summary": f"customer={customer_id}; conversation={conversation_summary}",
            }

        raise ValueError(f"Unsupported task: {task}")


def _extract_value(prompt: str, key: str) -> str:
    prefix = f"{key}="
    for line in prompt.splitlines():
        if line.startswith(prefix):
            return line[len(prefix) :]
    return ""
