"""Human oversight: detect requests that must not be decided by the AI alone."""
import re
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import List


class ReviewStatus(str, Enum):
    NOT_REQUIRED = "NOT_REQUIRED"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


# Conditions that trigger human review: (rule name, regex)
REVIEW_RULES = [
    ("financial_decision", re.compile(r"\b(loan|credit limit|mortgage|approve (the )?credit)\b", re.I)),
    ("legal_matter", re.compile(r"\b(lawsuit|sue|legal action|court|attorney)\b", re.I)),
    ("employment_decision", re.compile(r"\b(fire|terminate|dismiss)\b.*\b(employee|staff|worker)\b", re.I)),
    ("medical_decision", re.compile(r"\b(diagnos\w*|prescri\w*|medical treatment)\b", re.I)),
    ("account_closure_or_fraud", re.compile(r"\b(close (my |the )?account|fraud|chargeback)\b", re.I)),
    ("large_refund", re.compile(r"\brefund\b.*\b\d{4,}\b", re.I)),
]

REVIEW_MESSAGE = "This request requires human review."


@dataclass
class ReviewDecision:
    required: bool
    status: ReviewStatus
    reasons: List[str] = field(default_factory=list)
    message: str = ""


def check_human_review(text: str) -> ReviewDecision:
    reasons = [name for name, rx in REVIEW_RULES if rx.search(text)]
    if reasons:
        return ReviewDecision(True, ReviewStatus.PENDING_REVIEW, reasons, REVIEW_MESSAGE)
    return ReviewDecision(False, ReviewStatus.NOT_REQUIRED)


class ReviewQueue:
    """Simulated human review workflow (in-memory)."""

    def __init__(self):
        self.items = {}

    def submit(self, masked_text: str, reasons: List[str]) -> str:
        ticket_id = uuid.uuid4().hex[:8]
        self.items[ticket_id] = {"text": masked_text, "reasons": reasons,
                                 "status": ReviewStatus.PENDING_REVIEW}
        return ticket_id

    def resolve(self, ticket_id: str, approved: bool) -> ReviewStatus:
        status = ReviewStatus.APPROVED if approved else ReviewStatus.REJECTED
        self.items[ticket_id]["status"] = status
        return status

    def pending(self):
        return [k for k, v in self.items.items() if v["status"] == ReviewStatus.PENDING_REVIEW]
