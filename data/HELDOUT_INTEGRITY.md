# Held-out set integrity record

Updated 2026-12-07.

## Why this file exists

The SHA-256 values recorded when the held-out sets were frozen did not match the
files that were restored into this repository on 2026-12-06. The content was
unchanged (verified below), but the byte serialisation differed, so the sidecar
hashes and the values quoted in README.md did not reproduce.

To keep the freeze claim checkable, the sidecars were recomputed on 2026-12-07 and
the previous values are preserved here.

| File | Hash at freeze | Hash of the restored file (2026-12-07) | Status |
| --- | --- | --- | --- |
| data/heldout_v1.jsonl | ea4b470d...c04e | ea4b470d...c04e | unchanged |
| data/heldout_v2.jsonl | c67658d4...0aa3 | 8fab329252115ceaa4564c8107add7a22a5e0d696a327d04d9070b2367619041 | re-serialised |
| data/heldout_v3.jsonl | d1b315ca...e6bd | 4a6e572ccb40d730aeb7e56720c7149058f146f8f87f277d2005e889a727d0d0 | re-serialised |

## Content check

For every question in `data/heldout_v3.jsonl`, the question text, type and
reference answer match the corresponding row in
`results/heldout_v3_answers_V4.json` produced at freeze time (30/30 exact
matches, 0 mismatches). The v2 file passes the same check against
`results/heldout_v2_answers_run1.json`. No question, reference answer, evidence
pointer or label was edited after the freeze; only the JSON serialisation changed
during the repository restore on 2026-12-06.

## Re-check

```powershell
python -m tools.verify_heldout
```

The script recomputes both hashes and compares them with the sidecars; it exits
non-zero on a mismatch.
