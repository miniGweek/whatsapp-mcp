from whatsapp_mcp.storage import SQLiteStore


def test_sqlite_store_persists_contacts_messages_and_redacted_audit(tmp_path):
    db_path = tmp_path / "assistant.db"
    store = SQLiteStore(db_path)

    store.save_contact(alias="Rahul", whatsapp_address="whatsapp:+61411111111")
    store.save_outbound_message(
        {
            "sid": "SM123",
            "direction": "outbound",
            "to": "whatsapp:+61411111111",
            "from": "whatsapp:+15551230000",
            "status": "queued",
            "body": "secret ops note",
        }
    )
    store.write_audit_event(
        {
            "action": "send_whatsapp_message",
            "recipient_redacted": "whatsapp:***1111",
            "message_sid": "SM123",
            "status": "queued",
            "body_redacted": True,
        }
    )

    reopened = SQLiteStore(db_path)

    assert reopened.resolve_contact("rahul") == "whatsapp:+61411111111"
    assert reopened.list_messages(limit=10) == [
        {
            "sid": "SM123",
            "direction": "outbound",
            "from": "whatsapp:+15551230000",
            "to": "whatsapp:+61411111111",
            "status": "queued",
            "body": "secret ops note",
        }
    ]
    assert reopened.list_audit_events(limit=10) == [
        {
            "action": "send_whatsapp_message",
            "recipient_redacted": "whatsapp:***1111",
            "message_sid": "SM123",
            "status": "queued",
            "body_redacted": True,
        }
    ]


def test_sqlite_store_upserts_inbound_messages(tmp_path):
    store = SQLiteStore(tmp_path / "assistant.db")

    store.save_message(
        {
            "sid": "SM_IN",
            "direction": "inbound",
            "from": "whatsapp:+61411111111",
            "to": "whatsapp:+15551230000",
            "status": "received",
            "body": "ping",
        }
    )
    store.save_message(
        {
            "sid": "SM_IN",
            "direction": "inbound",
            "from": "whatsapp:+61411111111",
            "to": "whatsapp:+15551230000",
            "status": "read",
            "body": "ping",
        }
    )

    assert store.list_messages(limit=10) == [
        {
            "sid": "SM_IN",
            "direction": "inbound",
            "from": "whatsapp:+61411111111",
            "to": "whatsapp:+15551230000",
            "status": "read",
            "body": "ping",
        }
    ]


def test_sqlite_store_clamps_negative_and_large_limits(tmp_path):
    store = SQLiteStore(tmp_path / "assistant.db")
    for index in range(150):
        store.save_message(
            {
                "sid": f"SM_{index}",
                "direction": "inbound",
                "from": "whatsapp:+61411111111",
                "to": "whatsapp:+15551230000",
                "status": "received",
                "body": "ping",
            }
        )

    assert len(store.list_messages(limit=-1)) == 20
    assert len(store.list_messages(limit=10_000)) == 100
