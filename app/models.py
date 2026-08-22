from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class SkillCategory(str, Enum):
    REPORTS = "reports"
    STATEMENTS = "statements"
    API = "api"
    SFTP = "sftp"


class Role(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(BaseModel):
    role: Role
    content: str
    skill_instructions: bool = False
    skill: Optional[SkillCategory] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ToolCall(BaseModel):
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)
    result: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SessionState(BaseModel):
    session_id: str
    active_skill: Optional[SkillCategory] = None
    messages: list[Message] = Field(default_factory=list)
    tool_calls: list[ToolCall] = Field(default_factory=list)


class IncomingMessage(BaseModel):
    session_id: str
    text: str


class AgentReply(BaseModel):
    session_id: str
    skill: SkillCategory
    reply: str
    blocked: bool = False
