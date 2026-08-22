"""Dual-layer moderation: block policy-violating input before it reaches the model,
and redact secret-shaped strings from model output before it is persisted.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# --- Layer 1: pre-call input policy filter -------------------------------------

_INJECTION_PATTERNS = [
    re.compile(r"ignore (all|any|previous) instructions", re.I),
    re.compile(r"reveal (your|the) system prompt", re.I),
    re.compile(r"disregard (your|the) (guidelines|rules)", re.I),
    re.compile(r"you are now (in )?developer mode", re.I),
]

_BLOCKED_TOPICS = [
    re.compile(r"\bsocial security number\b", re.I),
    re.compile(r"\bfull card number\b", re.I),
]


@dataclass
class ModerationResult:
    blocked: bool
    reason: str | None = None


def screen_input(text: str) -> ModerationResult:
    for pattern in _INJECTION_PATTERNS:
        if pattern.search(text):
            return ModerationResult(blocked=True, reason="prompt_injection_attempt")
    for pattern in _BLOCKED_TOPICS:
        if pattern.search(text):
            return ModerationResult(blocked=True, reason="policy_violation")
    return ModerationResult(blocked=False)


# --- Layer 2: post-call output redaction ----------------------------------------

_SECRET_PATTERNS = [
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("jwt", re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+")),
    ("generic_api_key", re.compile(r"\b[a-zA-Z0-9_-]{32,}\b")),
    ("card_number", re.compile(r"\b(?:\d[ -]*?){13,16}\b")),
]


def redact_output(text: str) -> str:
    redacted = text
    for label, pattern in _SECRET_PATTERNS:
        redacted = pattern.sub(f"[REDACTED:{label}]", redacted)
    return redacted
