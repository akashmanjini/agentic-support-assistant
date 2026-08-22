"""Category-based skill routing with dynamic loading.

Only one skill's tool definitions and instructions are ever "hot" for a given
turn. When the active skill changes, the previous skill's instruction block is
stripped out of the conversation history that gets sent to the model — those
tokens were only relevant while that skill was active, and re-sending them on
every subsequent turn (regardless of topic) is the main source of unbounded
context growth in a multi-topic support agent.
"""
from __future__ import annotations

import re

from src.models import Message, Role, SkillCategory
from src.skills import api_skill, reports, sftp, statements
from src.skills.base import Skill

_REGISTRY: dict[SkillCategory, Skill] = {
    SkillCategory.REPORTS: reports.SKILL,
    SkillCategory.STATEMENTS: statements.SKILL,
    SkillCategory.API: api_skill.SKILL,
    SkillCategory.SFTP: sftp.SKILL,
}

_KEYWORDS: dict[SkillCategory, list[str]] = {
    SkillCategory.REPORTS: ["report", "export", "csv", "schedule"],
    SkillCategory.STATEMENTS: ["statement", "invoice", "billing", "charge"],
    SkillCategory.API: ["api", "endpoint", "401", "429", "rate limit", "webhook"],
    SkillCategory.SFTP: ["sftp", "ftp", "host key", "file transfer"],
}


def classify(text: str) -> SkillCategory:
    """Keyword-based classifier. In production this call is delegated to the LLM
    with a small routing prompt; kept rule-based here so the demo is deterministic
    and dependency-free.
    """
    lowered = text.lower()
    scores = {
        category: sum(1 for kw in keywords if re.search(re.escape(kw), lowered))
        for category, keywords in _KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return SkillCategory.STATEMENTS  # default: most common inbound category
    return best


def load_skill(category: SkillCategory) -> Skill:
    return _REGISTRY[category]


def switch_skill(messages: list[Message], new_category: SkillCategory) -> list[Message]:
    """Strips any previously-injected skill-instruction messages that don't belong
    to the new active skill, then appends the new skill's instructions.
    """
    kept = [
        m for m in messages
        if not (m.skill_instructions and m.skill != new_category)
    ]
    skill = load_skill(new_category)
    already_present = any(
        m.skill_instructions and m.skill == new_category for m in kept
    )
    if not already_present:
        kept.append(
            Message(
                role=Role.ASSISTANT,
                content=skill.instructions,
                skill_instructions=True,
                skill=new_category,
            )
        )
    return kept
