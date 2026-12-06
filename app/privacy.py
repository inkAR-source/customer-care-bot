"""PII detection and masking (emails, phone numbers)."""
import re
from dataclasses import dataclass

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Phone: optional +, starts and ends with a digit, 8+ chars total, allows spaces, dots, dashes, parentheses.
PHONE_RE = re.compile(r"(?<![\w])\+?\d[\d\s().-]{6,}\d(?![\w])")


@dataclass
class MaskResult:
    text: str
    emails_found: int = 0
    phones_found: int = 0

    @property
    def pii_detected(self) -> bool:
        return (self.emails_found + self.phones_found) > 0


def mask_pii(text: str) -> MaskResult:
    """Replace emails with [EMAIL] and phone numbers with [PHONE]."""
    # Emails first, so digits inside addresses are not treated as phones.
    text, emails = EMAIL_RE.subn("[EMAIL]", text)
    text, phones = PHONE_RE.subn("[PHONE]", text)
    return MaskResult(text=text, emails_found=emails, phones_found=phones)
