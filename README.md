# Multiagent Support Copilot

A small LLM-backed multi-agent workflow that triages, enriches, and resolves support tickets.

## Simple client brief

This project simulates how an internal support assistant can use multiple LLM-backed agents to handle customer tickets:
- a triage agent uses an LLM-style classification call
- a conversation agent uses an LLM-style context preparation call
- a resolution agent uses an LLM-style summarization call

The seeded bug is production-friendly for a demo:
- context is dropped during the escalation from the conversation agent to the resolution agent before the downstream LLM call
- slower downstream calls make the issue look like a handoff/runtime problem, which overlaps with the order project

## Why it is good for the remediation demo

- Easy to explain in business terms
- Clearly multi-agent
- Shows a different bug type from simple timeout handling
- Still shares enough wording to create project-selection ambiguity

## Project layout

- `src/support_copilot/models.py`
- `src/support_copilot/agents.py`
- `src/support_copilot/handoff.py`
- `src/support_copilot/llm_client.py`
- `src/support_copilot/runtime.py`
- `tests/test_handoff.py`

## Seeded issue

The handoff builder strips important customer and conversation fields before escalation to the resolution agent. The downstream LLM-style resolution path still runs, but with incomplete ticket context.

## Demo commands

```bash
pytest -q
```
