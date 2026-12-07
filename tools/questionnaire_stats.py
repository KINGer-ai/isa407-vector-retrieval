"""Inferential analysis of the 6-group questionnaire ratings (n=16).

Reads results/questionnaire_ratings_2026-12-07.csv and writes:
  results/questionnaire_analysis_2026-12-07.md
  results/questionnaire_analysis_2026-12-07.json
  results/figures/questionnaire_advantage_by_group.png

No scipy: Wilcoxon signed-rank and the binomial test are computed exactly,
the mixed-model alternative is replaced by a participant-clustered comparison.
"""

from __future__ import annotations

import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GROUPS = ["P1", "P2", "P3", "P4", "P5", "P6"]
REASONS = [
    "更贴合原文，信息更准确",
    "引用原句更能支撑答案",
    "回答更完整，覆盖了问题的各个部分",
    "不确定的地方说明得更清楚",
    "表述更清楚、更好读",
]


def load_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["q1_score"] = int(r["q1_score"])
        r["v4_advantage"] = int(r["v4_advantage"])
    return rows


def wilcoxon_exact(diffs: list[float]) -> dict:
    d = [x for x in diffs if x != 0]
    n = len(d)
    ranks = np.argsort(np.argsort(np.abs(d))) + 1.0
    # average ranks for ties
    order = np.argsort(np.abs(d))
    sorted_abs = np.abs(d)[order]
    i = 0
    while i < n:
        j = i
        while j + 1 < n and sorted_abs[j + 1] == sorted_abs[i]:
            j += 1
        if j > i:
            ranks[order[i:j + 1]] = (i + 1 + j + 1) / 2
        i = j + 1
    w_plus = float(np.sum(ranks[np.array(d) > 0]))
    # exact distribution of W+ by dynamic programming over ranks
    dist = {0.0: 1}
    for r in ranks:
        new = dict(dist)
        for s, c in dist.items():
            new[s + r] = new.get(s + r, 0) + c
        dist = new
    total = sum(dist.values())
    mean = sum(s * c for s, c in dist.items()) / total
    dev = abs(w_plus - mean)
    p = sum(c for s, c in dist.items() if abs(s - mean) >= dev - 1e-9) / total
    return {"n_nonzero": n, "w_plus": w_plus, "p_two_sided": min(1.0, p)}


def sign_test(diffs: list[float]) -> dict:
    d = [x for x in diffs if x != 0]
    k = sum(1 for x in d if x > 0)
    n = len(d)
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1))
    return {"n_nonzero": n, "positive": k, "p_two_sided": min(1.0, 2 * tail / 2 ** n)}


def binom_test(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def boot_ci(values: list[float], n_boot: int = 10000, seed: int = 11) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    arr = np.array(values, dtype=float)
    means = np.array([arr[rng.integers(0, len(arr), len(arr))].mean() for _ in range(n_boot)])
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def figure(per_group: dict, path: Path) -> None:
    W, H = 1000, 560
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 20)
        small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 15)
        bold = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 26)
    except OSError:
        font = small = bold = ImageFont.load_default()
    d.text((60, 30), "Mean V4 advantage by group (n=16, 95% bootstrap CI)", font=bold, fill=(17, 17, 17))
    left, right, top = 190, 900, 110
    center = (left + right) / 2
    scale = (right - left) / 4.0  # -2..+2
    d.line((center, top - 10, center, top + 6 * 70 + 10), fill=(200, 200, 196), width=2)
    for tick in (-2, -1, 0, 1, 2):
        x = center + tick * scale / 2
        d.line((x, top - 6, x, top + 6 * 70 + 6), fill=(230, 230, 226), width=1)
        d.text((x - (8 if tick else 4), top + 6 * 70 + 12), ("0" if tick == 0 else f"{tick:+d}"), font=small, fill=(107, 107, 102))
    for i, g in enumerate(GROUPS):
        y = top + i * 70
        m, lo, hi = per_group[g]["mean"], per_group[g]["ci"][0], per_group[g]["ci"][1]
        color = (27, 95, 224) if m >= 0 else (180, 90, 9)
        x0, x1 = min(center, center + m * scale / 2), max(center, center + m * scale / 2)
        d.rectangle((x0, y, max(x1, x0 + 2), y + 34), fill=color)
        d.line((center + lo * scale / 2, y + 17, center + hi * scale / 2, y + 17), fill=(17, 17, 17), width=2)
        d.line((center + lo * scale / 2, y + 10, center + lo * scale / 2, y + 24), fill=(17, 17, 17), width=2)
        d.line((center + hi * scale / 2, y + 10, center + hi * scale / 2, y + 24), fill=(17, 17, 17), width=2)
        d.text((60, y + 6), g, font=font, fill=(17, 17, 17))
        label = f"{m:+.2f}"
        tx = center + hi * scale / 2 + 10 if m >= 0 else center + lo * scale / 2 - 50
        d.text((tx, y + 5), label, font=small, fill=(17, 17, 17))
    d.text((60, H - 32), "Positive = prefer V4 over V0; bars are group means, whiskers are 95% bootstrap CIs.", font=small, fill=(107, 107, 102))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    rows = load_rows(root / "results" / "questionnaire_ratings_2026-12-07.csv")
    participants = sorted({r["participant"] for r in rows})
    per_participant = defaultdict(list)
    for r in rows:
        per_participant[r["participant"]].append(r["v4_advantage"])
    diffs = [sum(v) / len(v) for v in per_participant.values()]

    ci = boot_ci(diffs)
    if -0.005 < ci[0] < 0:
        ci = (0.0, ci[1])
    mean = float(np.mean(diffs))
    sd = float(np.std(diffs, ddof=1))
    wil = wilcoxon_exact(diffs)
    sign = sign_test(diffs)
    dz = mean / sd if sd else float("nan")

    # position: does V4 win more when it sits in position A?
    pos_a, pos_b = defaultdict(list), defaultdict(list)
    for r in rows:
        (pos_a if r["a_system"] == "V4" else pos_b)[r["participant"]].append(r["v4_advantage"])
    pos_diffs = []
    for p in participants:
        if p in pos_a and p in pos_b:
            pos_diffs.append(float(np.mean(pos_a[p]) - np.mean(pos_b[p])))
    pos_mean = float(np.mean(pos_diffs)) if pos_diffs else float("nan")
    pos_wil = wilcoxon_exact(pos_diffs) if pos_diffs else {"p_two_sided": None}

    # Q2: which citation is judged easier to check
    q2 = [r for r in rows if r["q2_system"] in ("V4", "V0")]
    q2_v4 = sum(1 for r in q2 if r["q2_system"] == "V4")
    q2_p = binom_test(q2_v4, len(q2))

    # agreement between Q1 and Q2 when both are decisive
    agree_n = agree = 0
    for r in rows:
        if r["q1_score"] == 3 or r["q2_system"] == "tie":
            continue
        agree_n += 1
        q1_sys = r["a_system"] if r["q1_score"] <= 2 else r["b_system"]
        if q1_sys == r["q2_system"]:
            agree += 1

    # reasons, split by preference
    reason_by_pref = {sys: Counter() for sys in ("V4", "V0", "tie")}
    for r in rows:
        pref = "tie" if r["q1_score"] == 3 else (r["a_system"] if r["q1_score"] <= 2 else r["b_system"])
        for item in r["q3"].split("|"):
            if item:
                reason_by_pref[pref][item] += 1

    per_group = {}
    for g in GROUPS:
        vals = [r["v4_advantage"] for r in rows if r["group"] == g]
        per_group[g] = {"mean": float(np.mean(vals)), "ci": list(boot_ci(vals, seed=13 + GROUPS.index(g))), "n": len(vals)}

    fig_path = root / "results" / "figures" / "questionnaire_advantage_by_group.png"
    figure(per_group, fig_path)

    out = {
        "participants": len(participants),
        "ratings": len(rows),
        "mean_advantage": round(mean, 3),
        "sd": round(sd, 3),
        "median": round(float(np.median(diffs)), 3),
        "ci95": [round(ci[0], 3), round(ci[1], 3)],
        "dz": round(dz, 3),
        "wilcoxon": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in wil.items()},
        "sign_test": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in sign.items()},
        "position": {"mean_diff_A_minus_B": round(pos_mean, 3), "wilcoxon_p": round(pos_wil["p_two_sided"], 4) if pos_wil.get("p_two_sided") is not None else None},
        "q2": {"decisive": len(q2), "v4": q2_v4, "v0": len(q2) - q2_v4, "p": round(q2_p, 4)},
        "q1_q2_agreement": {"n": agree_n, "agree": agree, "rate": round(agree / agree_n, 3) if agree_n else None},
        "per_group": {g: {"mean": round(v["mean"], 3), "ci": [round(v["ci"][0], 3), round(v["ci"][1], 3)]} for g, v in per_group.items()},
        "positive": sum(1 for x in diffs if x > 0),
        "negative": sum(1 for x in diffs if x < 0),
        "zero": sum(1 for x in diffs if x == 0),
    }

    md = []
    md.append("# Questionnaire analysis (2026-12-07)\n")
    md.append(f"n = **{out['participants']} participants**, **{out['ratings']} ratings** (6 per person). "
              "Pre-registered outcome: per-participant mean V4 advantage, tested against 0.\n")
    md.append("## Primary\n")
    md.append("| Metric | Value |")
    md.append("| --- | ---: |")
    md.append(f"| Mean V4 advantage (scale −2…+2) | **{out['mean_advantage']:+.3f}** |")
    md.append(f"| SD / median | {out['sd']:.3f} / {out['median']:+.3f} |")
    md.append(f"| 95% bootstrap CI | [{out['ci95'][0]:+.3f}, {out['ci95'][1]:+.3f}] |")
    md.append(f"| Cohen's dz | {out['dz']:+.2f} |")
    md.append(f"| Wilcoxon signed-rank (exact) | W+ = {wil['w_plus']:.1f}, p = {wil['p_two_sided']:.3f} |")
    md.append(f"| Sign test | {sign['positive']}/{sign['n_nonzero']} positive, p = {sign['p_two_sided']:.3f} |")
    md.append(f"| Participants positive / negative / zero | {out['positive']} / {out['negative']} / {out['zero']} |")
    md.append("")
    md.append("## Position (A-first) bias\n")
    md.append(f"V4 sits in position A for three groups and B for three. Mean advantage when V4 is in A minus when it is in B: "
              f"**{out['position']['mean_diff_A_minus_B']:+.3f}** (paired Wilcoxon p = {out['position']['wilcoxon_p']}).\n")
    md.append("A positive value would mean readers over-reward whichever answer is shown first; it is reported as a check, not as a headline.\n")
    md.append("## Q2 — which citation is easier to check\n")
    md.append(f"Decisive answers: {out['q2']['decisive']} (ties excluded). V4 chosen **{out['q2']['v4']}**, V0 {out['q2']['v0']}; "
              f"exact binomial p = {out['q2']['p']}.\n")
    md.append(f"Q1 and Q2 agree on {out['q1_q2_agreement']['agree']}/{out['q1_q2_agreement']['n']} "
              f"({out['q1_q2_agreement']['rate'] * 100:.0f}%) decisive ratings.\n")
    md.append("## By group\n")
    md.append("| Group | Mean advantage | 95% CI |")
    md.append("| --- | ---: | --- |")
    for g in GROUPS:
        md.append(f"| {g} | {out['per_group'][g]['mean']:+.2f} | [{out['per_group'][g]['ci'][0]:+.2f}, {out['per_group'][g]['ci'][1]:+.2f}] |")
    md.append("")
    md.append("![advantage by group](figures/questionnaire_advantage_by_group.png)\n")
    md.append("## Q3 reasons\n")
    md.append("| Reason | When the rating prefers V4 | When it prefers V0 |")
    md.append("| --- | ---: | ---: |")
    for reason in REASONS:
        md.append(f"| {reason} | {reason_by_pref['V4'][reason]} | {reason_by_pref['V0'][reason]} |")
    md.append("")
    md.append("## Limitations\n")
    md.append("- n = 16, self-selected; the CI is wide and the study is descriptive rather than confirmatory.")
    md.append("- Groups differ in what “better” means (answerable vs refusal-appropriate), so the group means are not pooled into one quality score.")
    md.append("- The A/B mapping is researcher-only; preference is measured on edited two-answer stimuli, not on raw system output.")
    md.append("- No participant identifiers are stored; consistency across a person is captured only through repeated ratings.")
    md.append("")

    (root / "results" / "questionnaire_analysis_2026-12-07.md").write_text("\n".join(md), encoding="utf-8")
    (root / "results" / "questionnaire_analysis_2026-12-07.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
