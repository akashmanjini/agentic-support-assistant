from app.models import SkillCategory
from app.skills.base import Skill

INSTRUCTIONS = """You are handling REPORTS inquiries. Help the user find, schedule,
or troubleshoot delivery of account/transaction reports. Ask for the report type
and date range before calling a tool."""


def get_report_status(report_id: str) -> dict:
    return {"report_id": report_id, "status": "generated", "rows": 1042}


SKILL = Skill(
    category=SkillCategory.REPORTS,
    instructions=INSTRUCTIONS,
    tools={"get_report_status": get_report_status},
)
