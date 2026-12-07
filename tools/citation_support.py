"""Deterministic citation support checks: quoted span must occur in cited evidence."""

from __future__ import annotations

import re
from dataclasses import dataclass

CITATION = re.compile(r"\[(\d+)\]")
QUOTE = re.compile(r"[「“\"']([^「」“”\"']{2,300})[」”\"']")
# A quote only counts for a citation when it is immediately followed by [n].
QUOTE_CITE = re.compile(
    r"[「『“‘\"]([^」』”\"]{2,300})[」』”\"]\s*[。，；：、,.;:!?！？\s]*\[(\d+)\]")
PUNCT = re.compile(r"[\s\u3000,，.。;；:：!！?？、·\-—_()（）\[\]【】\"'“”‘’「」『』…]+")
MIN_QUOTE_CHARS = 6


def normalize(text: str) -> str:
    return PUNCT.sub("", str(text or "")).lower()


def _quote_pairs(answer: str) -> dict[int, str]:
    """Map citation number to the quote written immediately before it.

    Earlier versions looked back 180 characters for any quote, which attached the
    previous sentence's quote to the next citation and produced false negatives.
    """
    pairs: dict[int, str] = {}
    for match in QUOTE_CITE.finditer(answer or ""):
        quote = match.group(1).strip()
        number = int(match.group(2))
        if quote and number not in pairs:
            pairs[number] = quote
    return pairs


@dataclass
class CitationCheck:
    number: int
    quote: str | None
    supported: bool
    reason: str
    kind: str = "quote"


def verify_citation(number: int, quote: str | None, evidence_text: str) -> CitationCheck:
    if quote is None or not quote:
        return CitationCheck(number, None, False, "no quoted span next to the citation")
    segments = [part for part in re.split(r"[…\.]{2,}|…", quote) if normalize(part)]
    if not segments:
        return CitationCheck(number, quote, False, "empty quote")
    haystack = normalize(evidence_text)
    for segment in segments:
        needle = normalize(segment)
        if len(needle) < MIN_QUOTE_CHARS:
            return CitationCheck(number, quote, False,
                                 f"quote too short ({len(needle)} chars) to verify")
        if needle not in haystack:
            return CitationCheck(number, quote, False, "quote not found in cited evidence")
    return CitationCheck(number, quote, True, "quote found in cited evidence")


def check_answer(answer: str, evidence: list[str]) -> dict:
    """Verify every [n] in an answer; evidence is 1-based by list position.

    A citation counts as verified only when a quote is attached directly to it.
    Citations without a quote are informational references, not failures; they
    are excluded from the support rate but still prevent a fully supported status.
    """
    pairs = _quote_pairs(answer)
    citations: list[CitationCheck] = []
    seen: set[int] = set()
    for match in CITATION.finditer(answer or ""):
        number = int(match.group(1))
        if number in seen:
            continue
        seen.add(number)
        quote = pairs.get(number)
        if not 1 <= number <= len(evidence):
            citations.append(CitationCheck(number, quote, False,
                                           "citation index out of range",
                                           "quote" if quote else "informational"))
            continue
        if quote is None:
            citations.append(CitationCheck(number, None, False,
                                           "no adjacent quote (informational)",
                                           "informational"))
            continue
        citations.append(verify_citation(number, quote, evidence[number - 1]))

    quoted = [item for item in citations if item.kind == "quote"]
    supported = [item for item in quoted if item.supported]
    if not citations:
        status = "no_citations"
    elif not quoted:
        status = "unquoted"
    elif len(supported) == len(quoted) and len(quoted) == len(citations):
        status = "supported"
    elif supported:
        status = "partially_supported"
    else:
        status = "unsupported"

    return {
        "status": status,
        "citations": [item.__dict__ for item in citations],
        "citation_count": len(citations),
        "quoted_count": len(quoted),
        "supported_count": len(supported),
        "informational_count": len([item for item in citations if item.kind == "informational"]),
        "support_rate": round(len(supported) / len(quoted), 4) if quoted else None,
        "quote_coverage": round(len(quoted) / len(citations), 4) if citations else None,
    }


def check_rows(rows: list[dict]) -> dict:
    """Aggregate over evaluation rows that carry answer and evidence."""
    per_row = []
    for row in rows:
        evidence = ["\n".join(item.get("passages") or [])
                    or item.get("text", "") for item in row.get("evidence") or []]
        verdict = check_answer(row.get("answer") or "", evidence)
        per_row.append({"qid": row.get("qid"), "type": row.get("type"), **verdict})
    supported = sum(item["supported_count"] for item in per_row)
    total = sum(item["citation_count"] for item in per_row)
    rows_with_citation = sum(1 for item in per_row if item["citation_count"])
    rows_supported = sum(1 for item in per_row if item["status"] == "supported")
    return {
        "rows": per_row,
        "answers": len(per_row),
        "answers_with_citations": rows_with_citation,
        "answers_fully_supported": rows_supported,
        "citation_support_rate": round(supported / total, 4) if total else None,
        "answer_support_rate": round(rows_supported / len(per_row), 4) if per_row else None,
    }
