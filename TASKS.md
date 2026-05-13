# Implementation Tasks

## Completed v1 Slice

1. Create Python package and test harness.
2. Implement assistant service send path.
3. Add recipient alias resolution and unknown-name guardrail.
4. Implement SQLite storage for contacts, messages, and redacted audit events.
5. Implement Twilio send adapter with free-form/template-window error translation.
6. Implement polling sync from Twilio to SQLite.
7. Register Claude-facing MCP tools over stdio.
8. Add setup documentation and eval prompts.

## Next Granular Tasks

### T1: Add Webhook Receiver

Files:

- `src/whatsapp_mcp/webhook.py`
- `tests/test_webhook.py`

Acceptance criteria:

- Exposes an HTTP endpoint for Twilio inbound/status callbacks.
- Validates Twilio signatures before accepting data.
- Upserts inbound/status events into SQLite.
- Returns TwiML/empty success response as appropriate.
- Tests cover valid signature, invalid signature, duplicate event, and status update.

### T2: Add Template Sending

Files:

- `src/whatsapp_mcp/service.py`
- `src/whatsapp_mcp/twilio_gateway.py`
- `src/whatsapp_mcp/server.py`
- `tests/test_template_sending.py`

Acceptance criteria:

- Adds `send_whatsapp_template`.
- Accepts a Twilio Content SID and variables.
- Does not require message body text.
- Error messages explain missing/invalid template variables.

### T3: Add Docker Packaging

Files:

- `Dockerfile`
- `.dockerignore`
- `README.md`

Acceptance criteria:

- Image runs stdio mode by default.
- Optional command runs Streamable HTTP mode.
- Runtime data path can be mounted as a volume.
- README includes environment variable and volume examples.

### T4: Add Streamable HTTP Transport

Files:

- `src/whatsapp_mcp/server.py`
- `README.md`
- `tests/test_server_config.py`

Acceptance criteria:

- `WHATSAPP_MCP_TRANSPORT=streamable-http` starts HTTP transport.
- Host/port can be configured.
- stdio remains the default.

### T5: Add Contact Import

Files:

- `src/whatsapp_mcp/contacts.py`
- `src/whatsapp_mcp/server.py`
- `tests/test_contacts_import.py`

Acceptance criteria:

- Imports CSV with `alias,whatsapp_address`.
- Rejects malformed WhatsApp addresses.
- Reports inserted/updated/skipped counts.

### T6: Add Message Body Redaction Mode

Files:

- `src/whatsapp_mcp/storage.py`
- `src/whatsapp_mcp/service.py`
- `tests/test_redaction_mode.py`

Acceptance criteria:

- Optional env var disables body persistence.
- Audit events remain body-free.
- `list_messages` clearly indicates when body text was not stored.
