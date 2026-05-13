import asyncio
import json

from whatsapp_mcp.server import create_mcp_app


class FakeService:
    def __init__(self):
        self.saved_contacts = []
        self.sent_messages = []

    def save_contact_alias(self, *, alias: str, whatsapp_address: str):
        self.saved_contacts.append(
            {"alias": alias, "whatsapp_address": whatsapp_address}
        )
        return {"alias": alias.lower(), "whatsapp_address": whatsapp_address}

    def send_message(self, *, recipient: str, body: str):
        self.sent_messages.append({"recipient": recipient, "body": body})
        return {"sid": "SM123", "status": "queued", "to": "whatsapp:+61411111111"}

    def sync_recent_messages(self, *, limit: int = 20):
        return {"synced": limit}

    def list_messages(self, *, limit: int = 20):
        return [{"sid": "SM_IN", "direction": "inbound", "body": "ping"}]


def test_mcp_app_registers_and_invokes_core_tools():
    service = FakeService()
    app = create_mcp_app(service)

    async def run():
        tools = await app.list_tools()
        tool_names = {tool.name for tool in tools}

        send_result = await app.call_tool(
            "send_whatsapp_message",
            {"recipient": "Rahul", "body": "hello"},
        )
        return tool_names, json.loads(send_result[0].text)

    tool_names, send_payload = asyncio.run(run())

    assert {
        "save_contact_alias",
        "send_whatsapp_message",
        "sync_recent_messages",
        "list_messages",
    }.issubset(tool_names)
    assert service.sent_messages == [{"recipient": "Rahul", "body": "hello"}]
    assert send_payload == {
        "sid": "SM123",
        "status": "queued",
        "to": "whatsapp:+61411111111",
    }
