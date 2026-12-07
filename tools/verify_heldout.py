"""Verify that the frozen held-out files match their sidecar hashes."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ok = True
    for name in ("heldout_v1", "heldout_v2", "heldout_v3"):
        data_file = DATA / f"{name}.jsonl"
        sidecar = DATA / f"{name}.sha256"
        if not data_file.exists() or not sidecar.exists():
            print(f"MISSING {name}")
            ok = False
            continue
        expected = sidecar.read_text(encoding="utf-8").split()[0].strip().lower()
        actual = digest(data_file)
        status = "OK" if expected == actual else "MISMATCH"
        if expected != actual:
            ok = False
        print(f"{status:8} {name}: {actual}")
    print("all frozen sets verified" if ok else "hash mismatch - see data/HELDOUT_INTEGRITY.md")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
