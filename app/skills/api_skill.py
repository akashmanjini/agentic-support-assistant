from app.models import SkillCategory
from app.skills.base import Skill

INSTRUCTIONS = """You are handling API integration inquiries. Help the developer
diagnose auth errors, rate limits, or malformed requests against the public API.
Ask for the endpoint and status code before speculating on causes."""


def verify_issuer(api_key_prefix: str) -> dict:
    return {"issuer_id": "iss_44", "tier": "sandbox", "api_key_prefix": api_key_prefix}


def check_rate_limit(issuer_id: str) -> dict:
    return {"issuer_id": issuer_id, "remaining": 850, "limit": 1000}


SKILL = Skill(
    category=SkillCategory.API,
    instructions=INSTRUCTIONS,
    tools={"verify_issuer": verify_issuer, "check_rate_limit": check_rate_limit},
)
