"""Bedrock prompt-caching helpers.

The Bedrock Converse API lets you mark a message/system block as cacheable by
inserting a `cachePoint` content block immediately after it. Subsequent calls that
repeat the same prefix skip re-processing (and re-billing) that portion of the
prompt. This module builds request payloads that mark the *stable* parts of a
conversation — the base system prompt and the active skill's instructions — as
cache points, while leaving the per-turn user content uncached.
"""
from __future__ import annotations

from typing import Any

CACHE_POINT: dict[str, Any] = {"cachePoint": {"type": "default"}}


def build_system_blocks(base_prompt: str, skill_instructions: str | None) -> list[dict]:
    blocks: list[dict] = [{"text": base_prompt}, CACHE_POINT]
    if skill_instructions:
        blocks.append({"text": skill_instructions})
        blocks.append(CACHE_POINT)
    return blocks


def build_converse_request(
    model_id: str,
    system_blocks: list[dict],
    messages: list[dict],
) -> dict:
    """Assembles a Bedrock `converse` request body with cache points applied."""
    return {
        "modelId": model_id,
        "system": system_blocks,
        "messages": messages,
    }
