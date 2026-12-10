"""
scoring.py - the Evidence Strength Score (0-100).

This measures HOW SOLID the evidence is, not whether the claim is true.
A claim can be FALSE with a Strong score (lots of good evidence says it's false).
It's plain Python math so you can explain every point of it in an interview:

  score = 100 x (0.5 x judge_confidence + 0.3 x agreement + 0.2 x source_coverage)

If no researcher used live web search, the score is capped at 50 (Moderate at most).

Test:  python scoring.py
"""
from urllib.parse import urlparse

# Which researcher stance "agrees" with each verdict.
VERDICT_TO_STANCE = {
    "TRUE": "supports",
    "MOSTLY_TRUE": "supports",
    "FALSE": "refutes",
    "MOSTLY_FALSE": "refutes",
    "MIXED": "mixed",
    "UNVERIFIABLE": "insufficient",
}

MAX_DOMAINS = 6  # 6 or more different websites = full source coverage
NO_SEARCH_CAP = 50  # without live web search there are no sources, so the score can't be "Strong"


def _domain(source: dict) -> str:
    """Grounding titles are usually a domain like 'who.int'. Fall back to the URL's host."""
    title = (source.get("title") or "").strip().lower()
    if title and " " not in title and "." in title:
        return title.removeprefix("www.")
    host = urlparse(source.get("uri") or "").netloc.lower()
    return host.removeprefix("www.") or title


def label_for(score: int) -> str:
    if score >= 70:
        return "Strong"
    if score >= 40:
        return "Moderate"
    return "Weak"


def compute_strength(verdict: str, judge_confidence: int, findings: list[dict]) -> dict:
    """Return a dict matching schemas.StrengthScore."""
    judge_confidence = max(0, min(100, int(judge_confidence or 0)))
    usable = [f for f in findings if f.get("stance") != "error"]

    if not usable:
        return {"score": 0, "label": "Weak", "judge_confidence": judge_confidence,
                "agreement": 0.0, "source_coverage": 0.0}

    expected = VERDICT_TO_STANCE.get(verdict, "insufficient")
    agreement = sum(1 for f in usable if f.get("stance") == expected) / len(usable)

    domains = {_domain(s) for f in usable for s in f.get("sources", [])}
    domains.discard("")
    source_coverage = min(len(domains), MAX_DOMAINS) / MAX_DOMAINS

    score = round(100 * (0.5 * judge_confidence / 100 + 0.3 * agreement + 0.2 * source_coverage))
    score = max(0, min(100, score))
    if not any(f.get("grounded", True) for f in usable):
        score = min(score, NO_SEARCH_CAP)
    return {
        "score": score,
        "label": label_for(score),
        "judge_confidence": judge_confidence,
        "agreement": round(agreement, 3),
        "source_coverage": round(source_coverage, 3),
    }


if __name__ == "__main__":
    def src(*names):
        return [{"title": n, "uri": f"https://{n}/page"} for n in names]

    cases = {
        "Strong FALSE (all 3 refute, 6 sites)": (
            "FALSE", 92,
            [{"stance": "refutes", "sources": src("who.int", "cdc.gov")},
             {"stance": "refutes", "sources": src("nih.gov", "bbc.com")},
             {"stance": "refutes", "sources": src("reuters.com", "afp.com")}],
        ),
        "Moderate MIXED (2 of 3 agree, 3 sites)": (
            "MIXED", 60,
            [{"stance": "mixed", "sources": src("a.com")},
             {"stance": "mixed", "sources": src("b.com")},
             {"stance": "supports", "sources": src("c.com")}],
        ),
        "No live search (capped at 50)": (
            "FALSE", 100,
            [{"stance": "refutes", "sources": [], "grounded": False}] * 3,
        ),
        "All researchers errored": (
            "UNVERIFIABLE", 0,
            [{"stance": "error", "sources": []}] * 3,
        ),
    }
    for name, (verdict, conf, findings) in cases.items():
        print(f"{name}: {compute_strength(verdict, conf, findings)}")
