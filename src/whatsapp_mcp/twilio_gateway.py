from __future__ import annotations

import os
from typing import Any

from whatsapp_mcp.safety import clamp_limit


class TwilioGatewayError(RuntimeError):
    pass


class TwilioWhatsAppGateway:
    def __init__(self, *, client: Any, from_address: str):
        self._client = client
        self._from_address = from_address

    @classmethod
    def from_env(cls) -> "TwilioWhatsAppGateway":
        account_sid = _required_env("TWILIO_ACCOUNT_SID")
        auth_token = _required_env("TWILIO_AUTH_TOKEN")
        from_address = _required_env("TWILIO_WHATSAPP_FROM")

        from twilio.rest import Client

        return cls(client=Client(account_sid, auth_token), from_address=from_address)

    def send_text(self, *, to: str, body: str) -> dict[str, str]:
        try:
            message = self._client.messages.create(
                from_=self._from_address,
                to=to,
                body=body,
            )
        except Exception as exc:
            raise TwilioGatewayError(_translate_twilio_error(exc)) from exc

        return {
            "sid": message.sid,
            "status": message.status,
            "to": message.to,
            "from_": message.from_,
        }

    def list_recent_messages(self, *, limit: int) -> list[dict[str, str]]:
        safe_limit = clamp_limit(limit)
        try:
            messages = self._client.messages.list(limit=safe_limit, to=self._from_address)
        except Exception as exc:
            raise TwilioGatewayError(_translate_twilio_error(exc)) from exc

        return [
            {
                "sid": message.sid,
                "direction": message.direction,
                "from": message.from_,
                "to": message.to,
                "status": message.status,
                "body": message.body,
            }
            for message in messages
        ]


def _required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _translate_twilio_error(exc: Exception) -> str:
    code = getattr(exc, "code", None)
    message = getattr(exc, "msg", None) or str(exc)
    if code == 63016 or "outside the allowed window" in message.lower():
        return (
            "Twilio rejected the free-form WhatsApp message. The conversation may be "
            "outside WhatsApp's 24-hour customer service window; use an approved "
            "template message instead."
        )
    status = getattr(exc, "status", None)
    if status:
        return f"Twilio request failed with HTTP {status}: {message}"
    return f"Twilio request failed: {message}"
