from whatsapp_mcp.service import WhatsAppAssistantService
from whatsapp_mcp.service import UnknownRecipientError


class FakeGateway:
    def __init__(self):
        self.sent = []
        self.recent_messages = []

    def send_text(self, *, to: str, body: str):
        self.sent.append({"to": to, "body": body})
        return {
            "sid": "SM123",
            "status": "queued",
            "to": to,
            "from_": "whatsapp:+15551230000",
        }

    def list_recent_messages(self, *, limit: int):
        return self.recent_messages[:limit]


class MemoryStore:
    def __init__(self):
        self.contacts = {"rahul": "whatsapp:+61411111111"}
        self.messages = []
        self.audit_events = []

    def resolve_contact(self, recipient: str):
        return self.contacts.get(recipient.lower())

    def save_outbound_message(self, message):
        self.messages.append(message)

    def save_message(self, message):
        self.messages.append(message)

    def save_contact(self, *, alias: str, whatsapp_address: str):
        normalized = alias.lower()
        self.contacts[normalized] = whatsapp_address
        return {"alias": normalized, "whatsapp_address": whatsapp_address}

    def list_messages(self, *, limit: int):
        return self.messages[:limit]

    def write_audit_event(self, event):
        self.audit_events.append(event)


def test_send_message_to_alias_resolves_recipient_and_audits_without_body():
    store = MemoryStore()
    gateway = FakeGateway()
    service = WhatsAppAssistantService(store=store, gateway=gateway)

    result = service.send_message(recipient="Rahul", body="secret ops note")

    assert result == {
        "sid": "SM123",
        "status": "queued",
        "to": "whatsapp:+61411111111",
    }
    assert gateway.sent == [{"to": "whatsapp:+61411111111", "body": "secret ops note"}]
    assert store.messages == [
        {
            "sid": "SM123",
            "direction": "outbound",
            "to": "whatsapp:+61411111111",
            "from": "whatsapp:+15551230000",
            "status": "queued",
            "body": "secret ops note",
        }
    ]
    assert store.audit_events == [
        {
            "action": "send_whatsapp_message",
            "recipient_redacted": "whatsapp:***1111",
            "message_sid": "SM123",
            "status": "queued",
            "body_redacted": True,
        }
    ]


def test_send_message_rejects_unknown_name_with_clear_error():
    store = MemoryStore()
    gateway = FakeGateway()
    service = WhatsAppAssistantService(store=store, gateway=gateway)

    try:
        service.send_message(recipient="Someone Unknown", body="hello")
    except UnknownRecipientError as exc:
        assert str(exc) == (
            "Unknown recipient 'Someone Unknown'. Use a whatsapp:+<countrycode><number> "
            "address or save a contact alias first."
        )
    else:
        raise AssertionError("Expected UnknownRecipientError")

    assert gateway.sent == []
    assert store.messages == []
    assert store.audit_events == []


def test_sync_recent_messages_saves_gateway_messages():
    store = MemoryStore()
    gateway = FakeGateway()
    gateway.recent_messages = [
        {
            "sid": "SM_IN",
            "direction": "inbound",
            "from": "whatsapp:+61411111111",
            "to": "whatsapp:+15551230000",
            "status": "received",
            "body": "ping",
        }
    ]
    service = WhatsAppAssistantService(store=store, gateway=gateway)

    result = service.sync_recent_messages(limit=20)

    assert result == {"synced": 1}
    assert store.messages == gateway.recent_messages
    assert store.audit_events == [
        {
            "action": "sync_recent_messages",
            "synced": 1,
            "body_redacted": True,
        }
    ]


def test_sync_recent_messages_clamps_requested_limit():
    store = MemoryStore()
    gateway = FakeGateway()
    gateway.recent_messages = [
        {
            "sid": f"SM_{index}",
            "direction": "inbound",
            "from": "whatsapp:+61411111111",
            "to": "whatsapp:+15551230000",
            "status": "received",
            "body": "ping",
        }
        for index in range(150)
    ]
    service = WhatsAppAssistantService(store=store, gateway=gateway)

    result = service.sync_recent_messages(limit=-1)

    assert result == {"synced": 20}
    assert len(store.messages) == 20


def test_service_saves_contact_alias_and_lists_messages():
    store = MemoryStore()
    gateway = FakeGateway()
    service = WhatsAppAssistantService(store=store, gateway=gateway)

    saved = service.save_contact_alias(
        alias="Mira", whatsapp_address="whatsapp:+61422222222"
    )
    messages = service.list_messages(limit=5)

    assert saved == {"alias": "mira", "whatsapp_address": "whatsapp:+61422222222"}
    assert store.resolve_contact("MIRA") == "whatsapp:+61422222222"
    assert messages == []
    assert store.audit_events == [
        {
            "action": "save_contact_alias",
            "recipient_redacted": "whatsapp:***2222",
            "body_redacted": True,
        }
    ]
