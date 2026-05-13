import os

from whatsapp_mcp.server import load_env_file


def test_load_env_file_sets_missing_environment_values(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "TWILIO_ACCOUNT_SID=AC123",
                "TWILIO_AUTH_TOKEN=token",
                "WHATSAPP_MCP_DB=/tmp/whatsapp.sqlite3",
            ]
        )
    )
    monkeypatch.delenv("TWILIO_ACCOUNT_SID", raising=False)
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "already-set")

    load_env_file(env_file)

    assert os.environ["TWILIO_ACCOUNT_SID"] == "AC123"
    assert os.environ["TWILIO_AUTH_TOKEN"] == "already-set"
    assert os.environ["WHATSAPP_MCP_DB"] == "/tmp/whatsapp.sqlite3"
