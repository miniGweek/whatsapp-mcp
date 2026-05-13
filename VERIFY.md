# Verification Plan

## Local Tests

Run:

```bash
.venv/bin/python -m pytest -q -s
```

Current coverage:

- Alias send path.
- Unknown recipient rejection.
- Polling sync.
- SQLite persistence/upsert behavior.
- Redacted audit events.
- Twilio adapter send/list/error translation.
- MCP tool registration and invocation through `FastMCP.call_tool`.

## Manual Claude Desktop Check

1. Install the package in a venv.
2. Add the Claude Desktop MCP config from `README.md`.
3. Restart Claude Desktop.
4. Ask Claude to save an alias:
   `Save Rahul as whatsapp:+61411111111`.
5. Ask Claude to send a short WhatsApp message to that alias.
6. Ask Claude to sync recent messages.
7. Ask Claude to list recent messages.

## Twilio Sandbox Check

1. Configure `TWILIO_WHATSAPP_FROM` to the sandbox sender.
2. Join the sandbox from a test WhatsApp account.
3. Save that number as a local alias.
4. Send a message through the MCP tool.
5. Reply in WhatsApp.
6. Run `sync_recent_messages`.
7. Confirm the reply appears in `list_messages`.

## MCP Inspector Check

Run the server under MCP Inspector and verify:

- The server starts over stdio.
- All four tools are listed with descriptions.
- Required arguments are visible.
- `save_contact_alias` works.
- `send_whatsapp_message` produces either a Twilio SID or a clear Twilio error.

## Security Checks

- Inspect `audit_events` rows and confirm message bodies are absent.
- Confirm `.env` is not committed.
- Confirm unknown names fail unless an alias exists.
- Confirm Twilio credentials are read from environment variables only.
