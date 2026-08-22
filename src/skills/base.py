from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from src.models import SkillCategory


@dataclass(frozen=True)
class Skill:
    category: SkillCategory
    instructions: str
    tools: dict[str, Callable]
