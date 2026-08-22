from src.models import Message, Role, SkillCategory
from src.skills.router import classify, switch_skill


def test_classify_routes_by_keyword():
    assert classify("Can you resend my last statement?") == SkillCategory.STATEMENTS
    assert classify("Getting a 429 rate limit on the API") == SkillCategory.API
    assert classify("Need help scheduling a CSV export report") == SkillCategory.REPORTS
    assert classify("SFTP host key changed, transfers failing") == SkillCategory.SFTP


def test_switch_skill_strips_previous_instructions():
    history = [
        Message(role=Role.USER, content="resend my statement"),
        Message(
            role=Role.ASSISTANT,
            content="statements instructions...",
            skill_instructions=True,
            skill=SkillCategory.STATEMENTS,
        ),
    ]

    updated = switch_skill(history, SkillCategory.API)

    assert not any(
        m.skill_instructions and m.skill == SkillCategory.STATEMENTS for m in updated
    )
    assert any(
        m.skill_instructions and m.skill == SkillCategory.API for m in updated
    )


def test_switch_skill_is_idempotent_for_same_skill():
    history = switch_skill([], SkillCategory.REPORTS)
    again = switch_skill(history, SkillCategory.REPORTS)
    instruction_messages = [m for m in again if m.skill_instructions]
    assert len(instruction_messages) == 1
