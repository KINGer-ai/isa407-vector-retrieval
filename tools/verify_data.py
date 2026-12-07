"""Verify downloaded data files against data/DATA_MANIFEST.md."""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^\| `([^`]+)` \| ([^|]+) \| `([0-9a-f]{64})` \|$")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    manifest = ROOT / "data" / "DATA_MANIFEST.md"
    rows = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line.strip())
        if m:
            rows.append((m.group(1), m.group(3)))
    if not rows:
        print("no rows parsed from", manifest)
        return 1
    ok = True
    for rel, expected in rows:
        path = ROOT / rel
        if not path.exists():
            print(f"MISSING  {rel}")
            ok = False
            continue
        actual = digest(path)
        status = "OK" if actual == expected else "MISMATCH"
        if actual != expected:
            ok = False
        print(f"{status:8} {rel}")
    print("all data files verified" if ok else "data check failed - see data/DATA_MANIFEST.md")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())