"""Audit logging in JSON Lines format. Secrets and PII are never written."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from app.privacy import mask_pii

USER_REQUEST_RECEIVED = "USER_REQUEST_RECEIVED"
PII_MASKED = "PII_MASKED"
HUMAN_REVIEW_REQUESTED = "HUMAN_REVIEW_REQUESTED"
AI_RESPONSE_GENERATED = "AI_RESPONSE_GENERATED"
GOVERNANCE_CONTROL_TRIGGERED = "GOVERNANCE_CONTROL_TRIGGERED"

SENSITIVE_KEYS = re.compile(r"password|passwd|api[_-]?key|token|secret|authorization", re.I)


def _sanitize(value):
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if SENSITIVE_KEYS.search(str(k)) else _sanitize(v))
                for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(v) for v in value]
    if isinstance(value, str):
        return mask_pii(value).text
    return value


class AuditLogger:
    def __init__(self, log_path="logs/audit.log"):
        self.path = Path(log_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log_event(self, event_type: str, **details) -> dict:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "details": _sanitize(details),
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    def read_events(self):
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
