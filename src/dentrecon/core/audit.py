"""Append-only, hash-chained audit log (SRS §1.3 item 21, NFR-SEC-002).

Tamper-evident only: each entry commits to the previous entry's hash, so any edit or
deletion breaks ``verify()``. True immutability (WORM storage) is tracked separately (DR-704).
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64


def _digest(entry: dict[str, Any]) -> str:
    canonical = json.dumps(entry, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode()).hexdigest()


class AuditLog:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _tail(self) -> tuple[int, str]:
        if not self.path.exists():
            return -1, GENESIS_HASH
        last: dict[str, Any] | None = None
        with self.path.open() as fh:
            for line in fh:
                if line.strip():
                    last = json.loads(line)
        if last is None:
            return -1, GENESIS_HASH
        return int(last["seq"]), str(last["hash"])

    def append(self, case_id: str, actor: str, event: str, data: dict[str, Any]) -> str:
        seq, prev_hash = self._tail()
        entry: dict[str, Any] = {
            "seq": seq + 1,
            "ts": datetime.now(UTC).isoformat(),
            "case_id": case_id,
            "actor": actor,
            "event": event,
            "data": data,
            "prev_hash": prev_hash,
        }
        entry["hash"] = _digest(entry)
        with self.path.open("a") as fh:
            fh.write(json.dumps(entry, sort_keys=True, default=str) + "\n")
        return str(entry["hash"])

    def verify(self) -> bool:
        if not self.path.exists():
            return True
        prev_hash, expected_seq = GENESIS_HASH, 0
        with self.path.open() as fh:
            for line in fh:
                if not line.strip():
                    continue
                entry = json.loads(line)
                stored = entry.pop("hash")
                if entry["seq"] != expected_seq or entry["prev_hash"] != prev_hash:
                    return False
                if _digest(entry) != stored:
                    return False
                prev_hash, expected_seq = stored, expected_seq + 1
        return True
