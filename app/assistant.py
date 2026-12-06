"""Customer support assistant with governance controls wired in."""
import uuid

from app import audit_logger as ev
from app.audit_logger import AuditLogger
from app.human_review import ReviewQueue, check_human_review
from app.privacy import mask_pii

AI_DISCLOSURE = "[AI-generated response] "


def mock_llm(prompt: str) -> str:
    """Stand-in for a real model call (replace with OpenAI/Anthropic/etc.)."""
    return f"Thank you for contacting support. We received: '{prompt}'. How can we help further?"


def handle_request(message, logger: AuditLogger, queue: ReviewQueue = None, llm=mock_llm) -> dict:
    queue = queue if queue is not None else ReviewQueue()
    request_id = uuid.uuid4().hex[:8]
    logger.log_event(ev.USER_REQUEST_RECEIVED, request_id=request_id, length=len(message))

    # 1. PII protection BEFORE anything reaches the model
    masked = mask_pii(message)
    if masked.pii_detected:
        logger.log_event(ev.PII_MASKED, request_id=request_id,
                         emails=masked.emails_found, phones=masked.phones_found)
        logger.log_event(ev.GOVERNANCE_CONTROL_TRIGGERED, request_id=request_id, control="PII_PROTECTION")

    # 2. Human oversight
    decision = check_human_review(masked.text)
    if decision.required:
        ticket = queue.submit(masked.text, decision.reasons)
        logger.log_event(ev.HUMAN_REVIEW_REQUESTED, request_id=request_id,
                         ticket_id=ticket, reasons=decision.reasons)
        logger.log_event(ev.GOVERNANCE_CONTROL_TRIGGERED, request_id=request_id, control="HUMAN_OVERSIGHT")
        return {"request_id": request_id, "status": decision.status.value,
                "response": decision.message, "ticket_id": ticket}

    # 3. AI response (only the masked text is sent)
    answer = AI_DISCLOSURE + llm(masked.text)
    logger.log_event(ev.AI_RESPONSE_GENERATED, request_id=request_id, response_length=len(answer))
    return {"request_id": request_id, "status": "ANSWERED", "response": answer}
