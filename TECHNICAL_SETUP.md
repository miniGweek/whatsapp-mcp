# Technical Setup

This guide is for developers or users who prefer manual setup.

## Install

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
cp .env.example .env
```

Edit `.env`:

```bash
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+15551230000
WHATSAPP_MCP_DB=.data/whatsapp-mcp.sqlite3
WHATSAPP_MCP_TRANSPORT=stdio
```

## Claude Desktop Config

Add an MCP server entry like this, adjusting paths for your machine:

```json
{
  "mcpServers": {
    "whatsapp-twilio": {
      "command": "/absolute/path/to/whatsapp-mcp/.venv/bin/whatsapp-mcp",
      "env": {
        "WHATSAPP_MCP_ENV_FILE": "/absolute/path/to/whatsapp-mcp/.env"
      }
    }
  }
}
```

Restart Claude Desktop after changing the config.

The `.env` file holds the Twilio secrets locally. Do not commit it.

## Run Tests

```bash
.venv/bin/python -m pytest -q -s
```

## Tools Exposed To Claude

- `save_contact_alias`: save or update a local name for a WhatsApp address.
- `send_whatsapp_message`: send a free-form text message.
- `sync_recent_messages`: poll Twilio for recent inbound messages.
- `list_messages`: list locally stored messages, newest first.

## Twilio Notes

Twilio WhatsApp is WhatsApp Business Platform access. It does not send from an existing personal WhatsApp app account unless that number is migrated or registered as a Twilio WhatsApp sender.

If Twilio rejects a free-form message because the WhatsApp customer-service window is closed, the connector returns an actionable error telling the model that an approved template is needed.

Template sending is intentionally outside the first slice.
