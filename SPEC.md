# Specification

## Goal

Build a local-first MCP connector that lets Claude Desktop operate a single Twilio WhatsApp sender for personal/ops assistant workflows.

## v1 Assumptions

- Single Twilio account.
- Single WhatsApp sender.
- Claude Desktop stdio is the first client.
- SQLite is the local persistence layer.
- Contact lookup is a local alias book, not WhatsApp contact sync.
- Inbound support starts with polling. Webhooks are a later slice.
- The AI may send directly.
- Audit logs must not include message bodies.

## Architecture

- `server.py`: MCP tool registration and stdio entrypoint.
- `service.py`: assistant workflow boundary used by MCP tools.
- `twilio_gateway.py`: Twilio adapter and error translation.
- `storage.py`: SQLite-backed storage implementation.

The MCP layer depends on service methods only. The service depends on a storage protocol and a gateway protocol. This keeps Twilio, SQLite, and future HTTP transport replaceable without changing tool contracts.

## Tool Contracts

### `save_contact_alias`

Input:

- `alias`: local name, case-insensitive.
- `whatsapp_address`: Twilio WhatsApp address, `whatsapp:+<countrycode><number>`.

Output:

- `alias`
- `whatsapp_address`

### `send_whatsapp_message`

Input:

- `recipient`: saved alias or explicit `whatsapp:+...` address.
- `body`: text body.

Output:

- `sid`
- `status`
- `to`

Errors:

- Unknown name: ask user for a WhatsApp address or save an alias.
- Twilio 24-hour window/template error: tell user an approved template is needed.

### `sync_recent_messages`

Input:

- `limit`, default 20.

Output:

- `synced`

### `list_messages`

Input:

- `limit`, default 20.

Output:

- List of local messages with `sid`, `direction`, `from`, `to`, `status`, `body`.

## Storage

SQLite tables:

- `contacts(alias, whatsapp_address)`
- `messages(sid, direction, from_address, to_address, status, body)`
- `audit_events(payload)`

Audit payloads are JSON and must not contain message bodies.

## Security

- No message bodies in audit events.
- Unknown names are rejected unless the user gives an explicit WhatsApp address.
- Twilio credentials are environment variables only.
- Direct sending is allowed by design for v1.

## Deferred

- Webhook receiver with Twilio signature validation.
- Template sending through Twilio Content API.
- Media/document messages.
- Streamable HTTP transport and Docker deployment.
- Contact import from Google/Apple/CSV.
