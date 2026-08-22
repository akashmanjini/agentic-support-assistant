from src.models import SkillCategory
from src.skills.base import Skill

INSTRUCTIONS = """You are handling STATEMENTS inquiries. Help the user locate a
billing statement, explain a line item, or resend a copy. Verify the account
before disclosing any statement contents."""


def lookup_account(email: str) -> dict:
    return {"user_id": "usr_1029", "issuer_id": "iss_44", "email": email}


def resend_statement(account_id: str, period: str) -> dict:
    return {"account_id": account_id, "period": period, "resent": True}


SKILL = Skill(
    category=SkillCategory.STATEMENTS,
    instructions=INSTRUCTIONS,
    tools={"lookup_account": lookup_account, "resend_statement": resend_statement},
)
