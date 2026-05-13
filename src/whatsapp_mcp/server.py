from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from whatsapp_mcp.service import WhatsAppAssistantService
from whatsapp_mcp.storage import SQLiteStore
from whatsapp_mcp.twilio_gateway import TwilioWhatsAppGateway


def create_mcp_app(service: Any) -> FastMCP:
    app = FastMCP(
        "whatsapp-twilio",
        instructions=(
            "Use these tools to send and review WhatsApp messages through a single "
            "Twilio WhatsApp sender. Prefer saved contact aliases for people; use "
            "explicit whatsapp:+<countrycode><number> addresses only when the user "
            "provides the number."
        ),
    )

    @app.tool(
        description=(
            "Save or update a local contact alias for a WhatsApp address. Use this "
            "before sending to a person by name. The address must use Twilio's "
            "WhatsApp format, for example whatsapp:+61411111111."
        )
    )
    def save_contact_alias(alias: str, whatsapp_address: str) -> dict:
        return service.save_contact_alias(
            alias=alias, whatsapp_address=whatsapp_address
        )

    @app.tool(
        description=(
            "Send a free-form WhatsApp text message through Twilio. Use a saved "
            "alias such as 'rahul' or an explicit whatsapp:+<countrycode><number> "
            "recipient. Do not use this for media or documents yet; if Twilio says "
            "the 24-hour window is closed, use an approved template in a later "
            "workflow."
        )
    )
    def send_whatsapp_message(recipient: str, body: str) -> dict:
        return service.send_message(recipient=recipient, body=body)

    @app.tool(
        description=(
            "Poll Twilio for recent inbound WhatsApp messages addressed to the "
            "configured sender and save them locally. Use this when the user asks "
            "whether anything new has arrived and no webhook mode is configured."
        )
    )
    def sync_recent_messages(limit: int = 20) -> dict:
        return service.sync_recent_messages(limit=limit)

    @app.tool(
        description=(
            "List locally stored WhatsApp messages, newest first. Use this after "
            "sync_recent_messages or when reviewing recent assistant activity. "
            "Results may include message bodies, so summarize carefully."
        )
    )
    def list_messages(limit: int = 20) -> list[dict]:
        return service.list_messages(limit=limit)

    return app


def create_service_from_env() -> WhatsAppAssistantService:
    load_env_file(_configured_env_file())
    db_path = Path(os.environ.get("WHATSAPP_MCP_DB", ".data/whatsapp-mcp.sqlite3"))
    return WhatsAppAssistantService(
        store=SQLiteStore(db_path),
        gateway=TwilioWhatsAppGateway.from_env(),
    )


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


def _configured_env_file() -> Path:
    env_file = os.environ.get("WHATSAPP_MCP_ENV_FILE")
    if env_file:
        return Path(env_file)
    return Path.cwd() / ".env"


def main() -> None:
    app = create_mcp_app(create_service_from_env())
    app.run(transport=os.environ.get("WHATSAPP_MCP_TRANSPORT", "stdio"))
