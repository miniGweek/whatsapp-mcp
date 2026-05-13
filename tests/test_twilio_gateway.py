from whatsapp_mcp.twilio_gateway import TwilioGatewayError
from whatsapp_mcp.twilio_gateway import TwilioWhatsAppGateway


class CreatedMessage:
    sid = "SM123"
    status = "queued"
    to = "whatsapp:+61411111111"
    from_ = "whatsapp:+15551230000"


class ListedMessage:
    sid = "SM_IN"
    direction = "inbound"
    status = "received"
    to = "whatsapp:+15551230000"
    from_ = "whatsapp:+61411111111"
    body = "ping"


class FakeMessages:
    def __init__(self):
        self.create_calls = []
        self.list_calls = []

    def create(self, **kwargs):
        self.create_calls.append(kwargs)
        return CreatedMessage()

    def list(self, **kwargs):
        self.list_calls.append(kwargs)
        return [ListedMessage()]


class FakeClient:
    def __init__(self):
        self.messages = FakeMessages()


def test_twilio_gateway_sends_whatsapp_text_with_configured_sender():
    client = FakeClient()
    gateway = TwilioWhatsAppGateway(client=client, from_address="whatsapp:+15551230000")

    result = gateway.send_text(to="whatsapp:+61411111111", body="hello")

    assert client.messages.create_calls == [
        {
            "from_": "whatsapp:+15551230000",
            "to": "whatsapp:+61411111111",
            "body": "hello",
        }
    ]
    assert result == {
        "sid": "SM123",
        "status": "queued",
        "to": "whatsapp:+61411111111",
        "from_": "whatsapp:+15551230000",
    }


def test_twilio_gateway_translates_template_window_failures():
    class TwilioLikeError(Exception):
        status = 400
        code = 63016
        msg = "Failed to send freeform message because you are outside the allowed window"

    class FailingMessages:
        def create(self, **kwargs):
            raise TwilioLikeError()

    class FailingClient:
        messages = FailingMessages()

    gateway = TwilioWhatsAppGateway(
        client=FailingClient(), from_address="whatsapp:+15551230000"
    )

    try:
        gateway.send_text(to="whatsapp:+61411111111", body="hello")
    except TwilioGatewayError as exc:
        assert str(exc) == (
            "Twilio rejected the free-form WhatsApp message. The conversation may be "
            "outside WhatsApp's 24-hour customer service window; use an approved "
            "template message instead."
        )
    else:
        raise AssertionError("Expected TwilioGatewayError")


def test_twilio_gateway_lists_recent_whatsapp_messages_for_sender():
    client = FakeClient()
    gateway = TwilioWhatsAppGateway(client=client, from_address="whatsapp:+15551230000")

    result = gateway.list_recent_messages(limit=5)

    assert client.messages.list_calls == [{"limit": 5, "to": "whatsapp:+15551230000"}]
    assert result == [
        {
            "sid": "SM_IN",
            "direction": "inbound",
            "from": "whatsapp:+61411111111",
            "to": "whatsapp:+15551230000",
            "status": "received",
            "body": "ping",
        }
    ]


def test_twilio_gateway_clamps_recent_message_limits():
    client = FakeClient()
    gateway = TwilioWhatsAppGateway(client=client, from_address="whatsapp:+15551230000")

    gateway.list_recent_messages(limit=-1)
    gateway.list_recent_messages(limit=10_000)

    assert client.messages.list_calls == [
        {"limit": 20, "to": "whatsapp:+15551230000"},
        {"limit": 100, "to": "whatsapp:+15551230000"},
    ]
