"""Multi-turn identity resolution.

Chat message history is subject to sliding-window compression (see
`session_store.SessionStore._apply_sliding_window`), so the assistant can't rely on
"the user told me their account ID three turns ago" once that turn scrolls out of
the window. Instead, identity is re-derived from the *tool-call history*, which is
never trimmed. Later tool calls that resolve identity take precedence over earlier
ones, so the agent self-corrects if a user switches accounts or issuers mid-session.
"""
from __future__ import annotations

from dataclasses import dataclass

from src.models import ToolCall

IDENTITY_BEARING_TOOLS = {
    "lookup_account",
    "verify_issuer",
    "resolve_user_from_email",
}


@dataclass
class ResolvedIdentity:
    user_id: str | None = None
    issuer_id: str | None = None
    source_tool: str | None = None


def resolve_identity(tool_calls: list[ToolCall]) -> ResolvedIdentity:
    """Scans tool-call history newest-first and returns the most recent identity
    resolution, allowing a later call to override an earlier (possibly stale) one.
    """
    for call in reversed(tool_calls):
        if call.tool not in IDENTITY_BEARING_TOOLS:
            continue
        user_id = call.result.get("user_id")
        issuer_id = call.result.get("issuer_id")
        if user_id or issuer_id:
            return ResolvedIdentity(
                user_id=user_id, issuer_id=issuer_id, source_tool=call.tool
            )
    return ResolvedIdentity()
