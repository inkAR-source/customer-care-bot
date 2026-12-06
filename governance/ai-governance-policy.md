# AI Governance Policy — Customer Support Assistant

## 1. Purpose and Scope
This policy governs the AI-powered customer support assistant. The assistant answers routine customer questions (orders, accounts, general information). It is **not** allowed to make final decisions on financial, legal, medical, or employment matters. The policy applies to all developers, operators, and reviewers of the application.

## 2. Data Protection
- All user messages pass through `app/privacy.py` **before** being sent to the AI model.
- Email addresses are replaced with `[EMAIL]`, phone numbers with `[PHONE]`.
- The AI model never receives the original PII; only masked text is processed.
- Audit logs do not store raw messages, passwords, API keys, or tokens. Sensitive keys are redacted automatically.
- Known limitation: detection is regex-based and may miss unusual formats (see risk R-07).

## 3. Human Oversight
`app/human_review.py` forwards a request to a human when it involves: loans/credit/mortgages, legal matters, employment decisions, medical decisions, account closure or fraud, or large refunds.
- The AI does not answer such requests; the user receives: *"This request requires human review."*
- The request gets status `PENDING_REVIEW` and a ticket in the (simulated) review queue.
- A human reviewer sets the status to `APPROVED` or `REJECTED`.

## 4. Transparency
Every AI-generated answer is prefixed with **"[AI-generated response]"**, so users know they are talking to an AI. Users are told when their request is handled by a human instead.

## 5. Audit Logging
Events are written to `logs/audit.log` (JSON Lines) with UTC timestamp and event type:
`USER_REQUEST_RECEIVED`, `PII_MASKED`, `HUMAN_REVIEW_REQUESTED`, `AI_RESPONSE_GENERATED`, `GOVERNANCE_CONTROL_TRIGGERED`.
Logs contain only metadata (request id, lengths, counters, reasons), never credentials or raw personal data.

## 6. Incident Reporting
Any governance or security issue (PII leak, prompt injection, wrong AI decision, log tampering) must be reported to the Compliance Officer within 24 hours via the project issue tracker (label `governance-incident`) or by email to the responsible owner listed in `risk-register.csv`. The report should include date, request id (from the audit log), description, and impact. Incidents are reviewed, the risk register is updated, and a regression test is added where possible.
