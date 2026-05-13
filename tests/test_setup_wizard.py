from pathlib import Path

from scripts.setup_wizard import build_claude_config
from scripts.setup_wizard import build_env
from scripts.setup_wizard import default_claude_config_path


def test_build_env_trims_values_and_uses_local_db_path():
    env = build_env(
        account_sid=" AC123 ",
        auth_token=" token ",
        whatsapp_from=" whatsapp:+15551230000 ",
        db_path=Path("/repo/.data/whatsapp-mcp.sqlite3"),
    )

    assert env == {
        "TWILIO_ACCOUNT_SID": "AC123",
        "TWILIO_AUTH_TOKEN": "token",
        "TWILIO_WHATSAPP_FROM": "whatsapp:+15551230000",
        "WHATSAPP_MCP_DB": "/repo/.data/whatsapp-mcp.sqlite3",
    }


def test_build_claude_config_contains_single_mcp_server():
    config = build_claude_config(
        command=Path("/repo/.venv/bin/whatsapp-mcp"),
        env_file=Path("/repo/.env"),
    )

    assert config == {
        "mcpServers": {
            "whatsapp-twilio": {
                "command": "/repo/.venv/bin/whatsapp-mcp",
                "env": {"WHATSAPP_MCP_ENV_FILE": "/repo/.env"},
            }
        }
    }


def test_default_claude_config_path_by_platform():
    home = Path("/home/person")

    assert default_claude_config_path(home, "Darwin") == (
        home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    )
    assert default_claude_config_path(home, "Windows") == (
        home / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
    )
    assert default_claude_config_path(home, "Linux") == (
        home / ".config" / "Claude" / "claude_desktop_config.json"
    )
