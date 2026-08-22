from src.tools.email_tool import (
    InternalJwtAuth,
    fetch_attachments,
    generate_reference_number,
    send_ticket_email,
)


def test_generate_reference_number_has_expected_shape():
    ref = generate_reference_number()
    assert ref.startswith("REF-")


def test_fetch_attachments_returns_one_per_key_in_local_mode():
    attachments = fetch_attachments(["a.pdf", "b.pdf", "c.pdf"])
    assert [a.key for a in attachments] == ["a.pdf", "b.pdf", "c.pdf"]
    assert all(a.bytes_ for a in attachments)


def test_fetch_attachments_empty_list():
    assert fetch_attachments([]) == []


def test_send_ticket_email_local_mode_does_not_call_ses():
    auth = InternalJwtAuth(signing_key="test-signing-key", issuer="support-agent")
    result = send_ticket_email(
        to_address="customer@example.com",
        subject="Your ticket update",
        body="We've resolved your issue.",
        attachment_keys=["log.txt"],
        auth=auth,
    )
    assert result["sent"] is False
    assert result["attachments_fetched"] == 1
    assert result["reference_number"].startswith("REF-")
