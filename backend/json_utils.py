"""
json_utils.py - read model output without ever crashing.

LLMs sometimes wrap JSON in ```json fences, add a sentence before it, or leave a
trailing comma. safe_parse_json tries a few cleanups in order and returns None
if nothing works. It NEVER raises an exception.

parse_labeled_lines reads the researcher's "STANCE: ... / CONFIDENCE: ... /
SUMMARY: ..." lines with forgiving regular expressions.

Test:  python json_utils.py
"""
import json
import re
from typing import Any

_FENCE_RE = re.compile(r"```(?:json|JSON)?\s*(.*?)\s*```", re.DOTALL)
_TRAILING_COMMA_RE = re.compile(r",\s*([}\]])")


def _try_load(text: str) -> Any:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None


def safe_parse_json(text: Any) -> dict | list | None:
    """Turn model text into a dict/list. Returns None (never raises) if it can't."""
    if text is None:
        return None
    if isinstance(text, (dict, list)):
        return text
    if not isinstance(text, str):
        try:
            text = str(text)
        except Exception:
            return None
    text = text.strip()
    if not text:
        return None

    # 1) plain JSON
    result = _try_load(text)
    if isinstance(result, (dict, list)):
        return result

    # 2) inside ```json ... ``` fences
    fence = _FENCE_RE.search(text)
    if fence:
        text = fence.group(1).strip()
        result = _try_load(text)
        if isinstance(result, (dict, list)):
            return result

    # 3) from the first { to the last } (drops chatty text around the JSON)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        text = text[start : end + 1]
        result = _try_load(text)
        if isinstance(result, (dict, list)):
            return result

    # 4) remove trailing commas like {"a": 1,} or [1, 2,]
    cleaned = _TRAILING_COMMA_RE.sub(r"\1", text)
    result = _try_load(cleaned)
    if isinstance(result, (dict, list)):
        return result

    # 5) give up politely
    return None


def first_sentence(text: str, max_chars: int = 240) -> str:
    """Return the first sentence of text (used as a default summary)."""
    text = (text or "").strip()
    if not text:
        return ""
    match = re.search(r"(.+?[.!?])(\s|$)", text, re.DOTALL)
    sentence = match.group(1) if match else text
    sentence = " ".join(sentence.split())
    return sentence[:max_chars]


def parse_labeled_lines(text: str, labels: list[str] | None = None) -> dict:
    """
    Read lines like 'STANCE: refutes' from the researcher's answer.

    Returns a dict with lowercase keys ("stance", "confidence", "summary") plus
    "body": the text with those label lines removed. Missing or messy values get
    safe defaults: stance="insufficient", confidence=50, summary=first sentence.
    """
    labels = labels or ["STANCE", "CONFIDENCE", "SUMMARY"]
    text = text or ""
    found: dict[str, str] = {}
    body_lines: list[str] = []

    for line in text.splitlines():
        # Allow markdown decorations like "**STANCE:** refutes" or "- Stance = refutes"
        plain = re.sub(r"[*_`#>]", "", line).strip().lstrip("-• ").strip()
        matched = False
        for label in labels:
            m = re.match(rf"^{label}\s*[:=\-]\s*(.*)$", plain, re.IGNORECASE)
            if m:
                found[label.lower()] = m.group(1).strip()
                matched = True
                break
        if not matched:
            body_lines.append(line)

    body = "\n".join(body_lines).strip()

    # stance: look for a known word anywhere in the value
    stance_raw = found.get("stance", "").lower()
    stance = "insufficient"
    for word in ("supports", "refutes", "mixed", "insufficient"):
        if word in stance_raw or word.rstrip("s") in stance_raw:
            stance = word
            break

    # confidence: first number, clamped to 0-100
    confidence = 50
    num = re.search(r"\d+(?:\.\d+)?", found.get("confidence", ""))
    if num:
        value = float(num.group(0))
        if value <= 1.0 and "." in num.group(0):  # model wrote 0.85 instead of 85
            value *= 100
        confidence = int(max(0, min(100, round(value))))

    summary = found.get("summary", "").strip() or first_sentence(body)

    return {"stance": stance, "confidence": confidence, "summary": summary, "body": body}


if __name__ == "__main__":
    samples = [
        '{"verdict": "FALSE", "confidence": 90}',
        '```json\n{"verdict": "TRUE", "confidence": 70}\n```',
        'Sure! Here is the JSON you asked for: {"verdict": "MIXED"} Hope it helps.',
        '{"key_evidence": ["a", "b",], "confidence": 60,}',
        "this is not json at all",
        None,
    ]
    for i, sample in enumerate(samples, 1):
        print(f"{i}. {safe_parse_json(sample)!r}")

    research = """Several health agencies say this is a myth.
**STANCE:** Refutes
Confidence = 0.85
- SUMMARY: There is no evidence hot water kills viruses inside the body."""
    print("\nLabeled lines:", parse_labeled_lines(research))
    print("Missing labels:", parse_labeled_lines("Nothing useful found. More text."))
