"""SQLite deduplication store and JSON snapshot exporter."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3

from ruleradar.models import AnalyzedItem

_SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}


def sort_items(items: list[AnalyzedItem]) -> list[AnalyzedItem]:
    """Sort items by published_at descending, then severity priority."""
    return sorted(
        items,
        key=lambda x: (
            -int(re.sub(r"[^0-9]", "", x.published_at)[:8] or "0"),
            _SEVERITY_ORDER.get(x.analysis.severity, 9),
            x.platform,
        ),
    )


class RadarStorage:
    """Persists analyzed compliance cards to SQLite and exports JSON snapshots."""

    def __init__(self, db_path: Path, snapshot_path: Path) -> None:
        self.db_path = db_path
        self.snapshot_path = snapshot_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.snapshot_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS items (
                    item_id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def has_item(self, item_id: str) -> bool:
        """Return True if item_id already exists in SQLite."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM items WHERE item_id = ? LIMIT 1",
                (item_id,),
            ).fetchone()
            return row is not None

    def seed_from_snapshot(self) -> int:
        """Populate empty SQLite store from snapshot JSON so curated items are preserved."""
        with self._connect() as conn:
            count_row = conn.execute("SELECT COUNT(*) FROM items").fetchone()
            existing_count = int(count_row[0]) if count_row else 0
        if existing_count > 0 or not self.snapshot_path.exists():
            return 0
        raw = json.loads(self.snapshot_path.read_text(encoding="utf-8"))
        items = [AnalyzedItem.model_validate(obj) for obj in raw]
        if items:
            self.upsert_items(items)
        return len(items)

    def upsert_items(self, items: list[AnalyzedItem]) -> None:
        """Insert or update items in SQLite and refresh JSON snapshot."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            for item in items:
                conn.execute(
                    """
                    INSERT INTO items (item_id, source_id, platform, published_at, payload_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(item_id) DO UPDATE SET
                        source_id = excluded.source_id,
                        platform = excluded.platform,
                        published_at = excluded.published_at,
                        payload_json = excluded.payload_json
                    """,
                    (
                        item.item_id,
                        item.source_id,
                        item.platform,
                        item.published_at,
                        item.model_dump_json(),
                        now,
                    ),
                )
            conn.commit()
        all_items = self.list_all_from_db()
        self.export_snapshot(all_items)

    def list_all_from_db(self) -> list[AnalyzedItem]:
        """Load all items from SQLite sorted cleanly."""
        with self._connect() as conn:
            rows = conn.execute("SELECT payload_json FROM items").fetchall()
        items = [AnalyzedItem.model_validate_json(r[0]) for r in rows]
        return sort_items(items)

    def export_snapshot(self, items: list[AnalyzedItem]) -> None:
        """Write sorted items list to data/latest_items.json."""
        sorted_list = sort_items(items)
        data = [item.model_dump(mode="json") for item in sorted_list]
        self.snapshot_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def load_snapshot(self) -> list[AnalyzedItem]:
        """Load items from snapshot JSON if present, falling back to SQLite."""
        if self.snapshot_path.exists():
            raw = json.loads(self.snapshot_path.read_text(encoding="utf-8"))
            items = [AnalyzedItem.model_validate(obj) for obj in raw]
            return sort_items(items)
        return self.list_all_from_db()
