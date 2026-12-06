from app.privacy import mask_pii


def test_email_masked():
    r = mask_pii("Write to john@example.com please")
    assert r.text == "Write to [EMAIL] please"
    assert r.emails_found == 1


def test_phone_masked():
    r = mask_pii("Call +123456789 now")
    assert "[PHONE]" in r.text and "123456789" not in r.text
    assert r.phones_found == 1


def test_example_from_assignment():
    r = mask_pii("My name is John. Contact me at john@example.com or +123456789.")
    assert r.text == "My name is John. Contact me at [EMAIL] or [PHONE]."
    assert r.pii_detected


def test_formatted_phone():
    assert mask_pii("Tel: +7 (727) 123-45-67").text == "Tel: [PHONE]"


def test_no_pii_unchanged():
    r = mask_pii("Where is my order?")
    assert r.text == "Where is my order?" and not r.pii_detected


def test_masked_text_reaches_llm(tmp_path):
    from app.assistant import handle_request
    from app.audit_logger import AuditLogger
    seen = []
    handle_request("mail me a@b.com", AuditLogger(tmp_path / "a.log"), llm=lambda p: seen.append(p) or "ok")
    assert seen == ["mail me [EMAIL]"]
