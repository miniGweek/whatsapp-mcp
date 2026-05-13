# Principal Engineer Review

Date: 2026-05-13

Scope: working tree review of the Twilio WhatsApp MCP v1 implementation.

## Original Findings

### HIGH: `.env` Was Not Ignored

README instructs users to create `.env`, but `.gitignore` did not ignore it. This could accidentally publish `TWILIO_AUTH_TOKEN`.

Status: Fixed.

Remediation:

- Added `.env` and `.env.*` to `.gitignore`.
- Kept `!.env.example` tracked.
- Added regression coverage in `tests/test_gitignore.py`.

### HIGH: Audit Events Stored WhatsApp Phone Numbers

Audit events included full WhatsApp addresses under `recipient`. Phone numbers are PII and should not be stored in audit logs.

Status: Fixed.

Remediation:

- Added `redact_whatsapp_address`, which stores only `whatsapp:***<last4>`.
- Updated send and contact-alias audit events to use `recipient_redacted`.
- Removed alias names from contact-alias audit events to keep audit records lean.
- Added regression coverage in service and SQLite tests.

### MEDIUM: Unbounded Message Limits

MCP callers could pass arbitrary limits. In SQLite, `LIMIT -1` returns all rows, including message bodies.

Status: Fixed.

Remediation:

- Added `clamp_limit`.
- Invalid limits below 1 default to 20.
- Limits above 100 are capped at 100.
- Applied clamping in service, SQLite storage, and Twilio gateway.
- Added regression coverage for negative and huge limits.

## Secret Scan

No real secrets were found in the working tree outside `.venv`.

The only credential-like strings are placeholders in `.env.example` and README examples.

## Verification

Latest verification after remediation:

```text
14 passed
```

## Push Gate

Do not push until the repository remote is confirmed by the user.

Expected candidate remote to confirm:

```text
github.com/minigweek/whatsapp-mcp
```
