from src.models import SkillCategory
from src.skills.base import Skill

INSTRUCTIONS = """You are handling SFTP inquiries. Help the user with credential
resets, host-key changes, or failed file transfers on the batch SFTP endpoint."""


def check_sftp_connectivity(host: str) -> dict:
    return {"host": host, "reachable": True, "last_login": "2026-08-20T03:11:00Z"}


SKILL = Skill(
    category=SkillCategory.SFTP,
    instructions=INSTRUCTIONS,
    tools={"check_sftp_connectivity": check_sftp_connectivity},
)
