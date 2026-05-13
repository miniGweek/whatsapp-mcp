from __future__ import annotations

from typing import Protocol

from whatsapp_mcp.safety import clamp_limit
from whatsapp_mcp.safety import redact_whatsapp_address


class MessageGateway(Protocol):
    def send_text(self, *, to: str, body: str) -> dict:
        ...

    def list_recent_messages(self, *, limit: int) -> list[dict]:
        ...


class AssistantStore(Protocol):
    def resolve_contact(self, recipient: str) -> str | None:
        ...

    def save_outbound_message(self, message: dict) -> None:
        ...

    def save_message(self, message: dict) -> None:
        ...

    def write_audit_event(self, event: dict) -> None:
        ...

    def save_contact(self, *, alias: str, whatsapp_address: str) -> dict:
        ...

    def list_messages(self, *, limit: int) -> list[dict]:
        ...


class UnknownRecipientError(ValueError):
    pass


class WhatsAppAssistantService:
    def __init__(self, *, store: AssistantStore, gateway: MessageGateway):
        self._store = store
        self._gateway = gateway

    def send_message(self, *, recipient: str, body: str) -> dict:
        to = self._resolve_recipient(recipient)
        sent = self._gateway.send_text(to=to, body=body)
        sid = sent["sid"]
        status = sent["status"]
        sender = sent.get("from_") or sent.get("from")

        self._store.save_outbound_message(
            {
                "sid": sid,
                "direction": "outbound",
                "to": to,
                "from": sender,
                "status": status,
                "body": body,
            }
        )
        self._store.write_audit_event(
            {
                "action": "send_whatsapp_message",
                "recipient_redacted": redact_whatsapp_address(to),
                "message_sid": sid,
                "status": status,
                "body_redacted": True,
            }
        )

        return {"sid": sid, "status": status, "to": to}

    def sync_recent_messages(self, *, limit: int = 20) -> dict:
        messages = self._gateway.list_recent_messages(limit=clamp_limit(limit))
        for message in messages:
            self._store.save_message(message)
        self._store.write_audit_event(
            {
                "action": "sync_recent_messages",
                "synced": len(messages),
                "body_redacted": True,
            }
        )
        return {"synced": len(messages)}

    def save_contact_alias(self, *, alias: str, whatsapp_address: str) -> dict:
        if not whatsapp_address.startswith("whatsapp:+"):
            raise ValueError(
                "WhatsApp addresses must use Twilio format: whatsapp:+<countrycode><number>."
            )
        saved = self._store.save_contact(alias=alias, whatsapp_address=whatsapp_address)
        self._store.write_audit_event(
            {
                "action": "save_contact_alias",
                "recipient_redacted": redact_whatsapp_address(whatsapp_address),
                "body_redacted": True,
            }
        )
        return saved

    def list_messages(self, *, limit: int = 20) -> list[dict]:
        return self._store.list_messages(limit=clamp_limit(limit))

    def _resolve_recipient(self, recipient: str) -> str:
        saved_contact = self._store.resolve_contact(recipient)
        if saved_contact:
            return saved_contact
        if recipient.startswith("whatsapp:+"):
            return recipient
        raise UnknownRecipientError(
            f"Unknown recipient '{recipient}'. Use a whatsapp:+<countrycode><number> "
            "address or save a contact alias first."
        )
