from app import audit_logger as ev
from app.assistant import handle_request
from app.audit_logger import AuditLogger


def types(logger):
    return [e["event_type"] for e in logger.read_events()]


def test_events_have_timestamp_and_type(tmp_path):
    lg = AuditLogger(tmp_path / "a.log")
    lg.log_event(ev.USER_REQUEST_RECEIVED, length=5)
    e = lg.read_events()[0]
    assert e["timestamp"] and e["event_type"] == ev.USER_REQUEST_RECEIVED


def test_normal_flow_events(tmp_path):
    lg = AuditLogger(tmp_path / "a.log")
    handle_request("Where is my order?", lg)
    assert types(lg) == [ev.USER_REQUEST_RECEIVED, ev.AI_RESPONSE_GENERATED]


def test_pii_events(tmp_path):
    lg = AuditLogger(tmp_path / "a.log")
    handle_request("my mail is a@b.com", lg)
    t = types(lg)
    assert ev.PII_MASKED in t and ev.GOVERNANCE_CONTROL_TRIGGERED in t


def test_human_review_events(tmp_path):
    lg = AuditLogger(tmp_path / "a.log")
    handle_request("Should this customer receive a loan?", lg)
    t = types(lg)
    assert ev.HUMAN_REVIEW_REQUESTED in t and ev.GOVERNANCE_CONTROL_TRIGGERED in t
    assert ev.AI_RESPONSE_GENERATED not in t


def test_no_secrets_or_pii_in_log(tmp_path):
    lg = AuditLogger(tmp_path / "a.log")
    lg.log_event("TEST", api_key="sk-123", password="pw", note="mail john@example.com +123456789")
    raw = (tmp_path / "a.log").read_text()
    assert "sk-123" not in raw and "pw" not in raw
    assert "john@example.com" not in raw and "123456789" not in raw


def test_raw_message_not_stored(tmp_path):
    lg = AuditLogger(tmp_path / "a.log")
    handle_request("secret order for john@example.com", lg)
    assert "john@example.com" not in (tmp_path / "a.log").read_text()
