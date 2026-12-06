from app.assistant import handle_request
from app.audit_logger import AuditLogger
from app.human_review import ReviewQueue, ReviewStatus, check_human_review


def test_loan_requires_review():
    d = check_human_review("Should this customer receive a loan?")
    assert d.required and d.status == ReviewStatus.PENDING_REVIEW
    assert d.message == "This request requires human review."


def test_legal_requires_review():
    assert check_human_review("I want to sue your company").required


def test_normal_request_not_reviewed():
    d = check_human_review("How do I reset my password?")
    assert not d.required and d.status == ReviewStatus.NOT_REQUIRED


def test_pipeline_forwards_and_skips_llm(tmp_path):
    called = []
    q = ReviewQueue()
    r = handle_request("Should this customer receive a loan?", AuditLogger(tmp_path / "a.log"),
                       q, llm=lambda p: called.append(p) or "x")
    assert r["status"] == "PENDING_REVIEW" and not called
    assert r["ticket_id"] in q.pending()


def test_queue_resolution():
    q = ReviewQueue()
    t = q.submit("loan?", ["financial_decision"])
    assert q.resolve(t, approved=False) == ReviewStatus.REJECTED
    assert q.pending() == []
