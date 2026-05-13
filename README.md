# WhatsApp MCP via Twilio

Local-first MCP connector for sending and reviewing WhatsApp messages through a single Twilio WhatsApp sender. The day-one target is Claude Desktop over stdio; the code keeps the service, Twilio adapter, and SQLite storage separate so Streamable HTTP and Docker can be added later.

## What v1 Does

- Sends free-form WhatsApp text messages through Twilio.
- Saves local contact aliases such as `rahul -> whatsapp:+61411111111`.
- Polls Twilio for recent inbound messages addressed to the configured sender.
- Stores contacts, message metadata, message bodies, and redacted audit events in SQLite.
- Avoids logging message bodies in audit events.

Twilio WhatsApp is WhatsApp Business Platform access. It does not send from an existing personal WhatsApp app account unless that number is migrated/registered as a Twilio WhatsApp sender.

## Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
cp .env.example .env
```

Set these environment variables:

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_WHATSAPP_FROM`, for example `whatsapp:+15551230000`
- `WHATSAPP_MCP_DB`, optional, defaults to `.data/whatsapp-mcp.sqlite3`

## Run Tests

```bash
.venv/bin/python -m pytest -q -s
```

## Claude Desktop Config

Add an MCP server entry like this, adjusting the absolute paths:

```json
{
  "mcpServers": {
    "whatsapp-twilio": {
      "command": "/home/rahul/code/ai/whatsapp-mcp/.venv/bin/whatsapp-mcp",
      "env": {
        "TWILIO_ACCOUNT_SID": "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        "TWILIO_AUTH_TOKEN": "your_auth_token",
        "TWILIO_WHATSAPP_FROM": "whatsapp:+15551230000",
        "WHATSAPP_MCP_DB": "/home/rahul/code/ai/whatsapp-mcp/.data/whatsapp-mcp.sqlite3"
      }
    }
  }
}
```

## Tools

- `save_contact_alias`: save/update a local name for a WhatsApp address.
- `send_whatsapp_message`: send a free-form text message.
- `sync_recent_messages`: poll Twilio for recent inbound messages.
- `list_messages`: list locally stored messages, newest first.

## Notes

If Twilio rejects a free-form message because the WhatsApp customer-service window is closed, the connector returns an actionable error telling the model to use an approved template. Template sending is intentionally not in the first slice.
