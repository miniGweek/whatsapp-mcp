#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def venv_python(root: Path) -> Path:
    if platform.system() == "Windows":
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def venv_command(root: Path) -> Path:
    if platform.system() == "Windows":
        return root / ".venv" / "Scripts" / "whatsapp-mcp.exe"
    return root / ".venv" / "bin" / "whatsapp-mcp"


def default_claude_config_path(home: Path, system_name: str | None = None) -> Path:
    system_name = system_name or platform.system()
    if system_name == "Darwin":
        return home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    if system_name == "Windows":
        return home / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
    return home / ".config" / "Claude" / "claude_desktop_config.json"


def build_env(
    *,
    account_sid: str,
    auth_token: str,
    whatsapp_from: str,
    db_path: Path,
) -> dict[str, str]:
    return {
        "TWILIO_ACCOUNT_SID": account_sid.strip(),
        "TWILIO_AUTH_TOKEN": auth_token.strip(),
        "TWILIO_WHATSAPP_FROM": whatsapp_from.strip(),
        "WHATSAPP_MCP_DB": str(db_path),
    }


def build_claude_config(command: Path, env_file: Path) -> dict:
    return {
        "mcpServers": {
            "whatsapp-twilio": {
                "command": str(command),
                "env": {
                    "WHATSAPP_MCP_ENV_FILE": str(env_file),
                },
            }
        }
    }


def write_env_file(path: Path, env: dict[str, str]) -> None:
    lines = [f"{key}={value}" for key, value in env.items()]
    lines.append("WHATSAPP_MCP_TRANSPORT=stdio")
    path.write_text("\n".join(lines) + "\n")


def install_package(root: Path) -> None:
    python = venv_python(root)
    if not python.exists():
        subprocess.run([sys.executable, "-m", "venv", str(root / ".venv")], check=True)
    subprocess.run([str(python), "-m", "pip", "install", "-e", "."], cwd=root, check=True)


def prompt(label: str, *, default: str | None = None, secret: bool = False) -> str:
    suffix = f" [{default}]" if default else ""
    if secret:
        import getpass

        value = getpass.getpass(f"{label}{suffix}: ").strip()
    else:
        value = input(f"{label}{suffix}: ").strip()
    if not value and default:
        return default
    return value


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Set up WhatsApp MCP for Claude Desktop."
    )
    parser.add_argument(
        "--skip-install",
        action="store_true",
        help="Only generate .env and Claude Desktop config guidance.",
    )
    args = parser.parse_args()

    root = repo_root()
    db_path = root / ".data" / "whatsapp-mcp.sqlite3"
    env_path = root / ".env"

    print("WhatsApp MCP setup wizard")
    print("You will need your Twilio Account SID, Auth Token, and WhatsApp sender.")
    print("These values are saved only to your local .env file.\n")

    account_sid = prompt("Twilio Account SID")
    auth_token = prompt("Twilio Auth Token", secret=True)
    whatsapp_from = prompt("Twilio WhatsApp sender", default="whatsapp:+15551230000")
    env = build_env(
        account_sid=account_sid,
        auth_token=auth_token,
        whatsapp_from=whatsapp_from,
        db_path=db_path,
    )

    if not args.skip_install:
        install_package(root)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    write_env_file(env_path, env)

    config = build_claude_config(command=venv_command(root), env_file=env_path)
    config_path = default_claude_config_path(Path.home())

    print("\nSaved local settings to .env.")
    print("\nAdd this MCP server entry to Claude Desktop:")
    print(json.dumps(config, indent=2))
    print(f"\nTypical Claude Desktop config file location: {config_path}")
    print("\nRestart Claude Desktop after updating the config.")


if __name__ == "__main__":
    main()
