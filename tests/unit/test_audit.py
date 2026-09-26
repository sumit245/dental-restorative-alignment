import json
from pathlib import Path

from dentrecon.core.audit import AuditLog


def test_chain_verifies(tmp_path: Path) -> None:
    log = AuditLog(tmp_path / "audit.jsonl")
    for i in range(3):
        log.append("case-1", "tester", "event", {"i": i})
    assert log.verify()


def test_tamper_detected(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    log = AuditLog(path)
    log.append("case-1", "tester", "a", {"v": 1})
    log.append("case-1", "tester", "b", {"v": 2})
    lines = path.read_text().splitlines()
    entry = json.loads(lines[0])
    entry["data"]["v"] = 99
    lines[0] = json.dumps(entry, sort_keys=True)
    path.write_text("\n".join(lines) + "\n")
    assert not log.verify()


def test_deletion_detected(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    log = AuditLog(path)
    for i in range(3):
        log.append("case-1", "tester", "e", {"i": i})
    lines = path.read_text().splitlines()
    path.write_text("\n".join([lines[0], lines[2]]) + "\n")
    assert not log.verify()
