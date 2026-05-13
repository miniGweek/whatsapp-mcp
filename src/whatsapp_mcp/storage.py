from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from whatsapp_mcp.safety import clamp_limit


class SQLiteStore:
    def __init__(self, db_path: str | Path):
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._migrate()

    def save_contact(self, *, alias: str, whatsapp_address: str) -> dict[str, str]:
        normalized_alias = alias.strip().lower()
        with self._connect() as conn:
            conn.execute(
                """
                insert into contacts(alias, whatsapp_address)
                values (?, ?)
                on conflict(alias) do update set whatsapp_address = excluded.whatsapp_address
                """,
                (normalized_alias, whatsapp_address),
            )
        return {"alias": normalized_alias, "whatsapp_address": whatsapp_address}

    def resolve_contact(self, recipient: str) -> str | None:
        with self._connect() as conn:
            row = conn.execute(
                "select whatsapp_address from contacts where alias = ?",
                (recipient.strip().lower(),),
            ).fetchone()
        return row["whatsapp_address"] if row else None

    def save_outbound_message(self, message: dict[str, Any]) -> None:
        self.save_message(message)

    def save_message(self, message: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                insert into messages(sid, direction, from_address, to_address, status, body)
                values (?, ?, ?, ?, ?, ?)
                on conflict(sid) do update set
                  direction = excluded.direction,
                  from_address = excluded.from_address,
                  to_address = excluded.to_address,
                  status = excluded.status,
                  body = excluded.body
                """,
                (
                    message["sid"],
                    message["direction"],
                    message.get("from"),
                    message["to"],
                    message["status"],
                    message.get("body"),
                ),
            )

    def list_messages(self, *, limit: int) -> list[dict[str, Any]]:
        safe_limit = clamp_limit(limit)
        with self._connect() as conn:
            rows = conn.execute(
                """
                select sid, direction, from_address, to_address, status, body
                from messages
                order by id desc
                limit ?
                """,
                (safe_limit,),
            ).fetchall()
        return [
            {
                "sid": row["sid"],
                "direction": row["direction"],
                "from": row["from_address"],
                "to": row["to_address"],
                "status": row["status"],
                "body": row["body"],
            }
            for row in rows
        ]

    def write_audit_event(self, event: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                "insert into audit_events(payload) values (?)",
                (json.dumps(event, sort_keys=True),),
            )

    def list_audit_events(self, *, limit: int) -> list[dict[str, Any]]:
        safe_limit = clamp_limit(limit)
        with self._connect() as conn:
            rows = conn.execute(
                "select payload from audit_events order by id desc limit ?",
                (safe_limit,),
            ).fetchall()
        return [json.loads(row["payload"]) for row in rows]

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _migrate(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                create table if not exists contacts (
                  alias text primary key,
                  whatsapp_address text not null
                );

                create table if not exists messages (
                  id integer primary key autoincrement,
                  sid text not null unique,
                  direction text not null,
                  from_address text,
                  to_address text not null,
                  status text not null,
                  body text
                );

                create table if not exists audit_events (
                  id integer primary key autoincrement,
                  payload text not null
                );
                """
            )
