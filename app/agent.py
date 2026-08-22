"""Orchestration: classify -> route/load skill -> (call model, mocked here) ->
moderate output -> persist.

The actual Bedrock `converse` call is stubbed out (`_call_model`) so the project
runs without AWS credentials or a live API key. Swap it for a real
`bedrock-runtime` client call using `prompt_cache.build_converse_request` and it
becomes a working Bedrock-backed agent.
"""
from __future__ import annotations

from app.identity import resolve_identity
from app.models import AgentReply, IncomingMessage, Message, Role
from app.moderation import redact_output, screen_input
from app.prompt_cache import build_system_blocks
from app.session_store import SessionStore
from app.skills.router import classify, switch_skill

BASE_SYSTEM_PROMPT = (
    "You are a Tier-1 support assistant. Be concise, verify identity before "
    "disclosing account details, and escalate anything outside your skill scope."
)

_store = SessionStore()


def _call_model(system_blocks: list[dict], history: list[Message], user_text: str) -> str:
    """Placeholder for the real Bedrock Converse call. Deterministic so tests and
    demos don't require network access.
    """
    return f"Got it — here's how I can help with: {user_text[:120]}"


def handle_message(incoming: IncomingMessage) -> AgentReply:
    moderation = screen_input(incoming.text)
    if moderation.blocked:
        return AgentReply(
            session_id=incoming.session_id,
            skill=classify(incoming.text),
            reply="I can't help with that request.",
            blocked=True,
        )

    state = _store.load(incoming.session_id)
    category = classify(incoming.text)

    if state.active_skill != category:
        state.messages = switch_skill(state.messages, category)
        state.active_skill = category

    identity = resolve_identity(state.tool_calls)

    skill_instructions = next(
        (m.content for m in state.messages if m.skill_instructions and m.skill == category),
        None,
    )
    system_blocks = build_system_blocks(BASE_SYSTEM_PROMPT, skill_instructions)

    state.messages.append(Message(role=Role.USER, content=incoming.text))
    raw_reply = _call_model(system_blocks, state.messages, incoming.text)
    reply = redact_output(raw_reply)

    state.messages.append(Message(role=Role.ASSISTANT, content=reply))
    _store.save(state)

    return AgentReply(
        session_id=incoming.session_id,
        skill=category,
        reply=reply,
        blocked=False,
    )
