"""
prompts.py - builds the text we send to each agent.

Each function takes the mode dict (from modes.py) so the same code works for all
6 modes. Keeping prompts here (not inside agents.py) makes them easy to tweak.

Test:  python prompts.py
"""
import json

PLANNER_SYSTEM = (
    "You are the Planner in a fact-checking team. You never answer the claim yourself. "
    "You break it into exactly 3 short, specific, searchable questions that together decide "
    "whether the claim is true."
)

RESEARCHER_NO_SEARCH_SYSTEM = (
    "You are a careful Researcher in a fact-checking team. You do NOT have web access right now, "
    "so answer only from well-established knowledge. Name the organisations or studies you rely on, "
    "never invent URLs, and say 'insufficient' when you are not sure or the topic may have changed recently."
)

RESEARCHER_SYSTEM = (
    "You are a careful Researcher in a fact-checking team. Use Google Search to find current, "
    "reliable evidence. Be factual and concise. Do not invent sources or URLs."
)

JUDGE_SYSTEM = (
    "You are the Judge in a fact-checking team. You read the researchers' findings and give a "
    "fair, evidence-based verdict. You only use evidence from the findings, never outside guesses."
)


def planner_prompt(claim: str, mode: dict) -> str:
    return f"""Mode: {mode['name']}
What the 3 questions must cover:
{mode['planner_focus']}

Claim to check:
\"\"\"{claim}\"\"\"

Rules:
- Exactly 3 questions, each one sentence, each answerable with a web search.
- Make each question self-contained (repeat names, places and dates from the claim).
- Return JSON: {{"sub_questions": ["...", "...", "..."]}}"""


def researcher_prompt(claim: str, question: str, mode: dict, grounded: bool = True) -> str:
    how = (
        "Search the web, then write"
        if grounded
        else "You cannot search the web, so using only well-established knowledge, write"
    )
    return f"""Mode: {mode['name']}
Original claim (for context): \"\"\"{claim}\"\"\"

Your question: {question}

Source guidance: {mode['researcher_focus']}

{how} a short answer (4-8 sentences) with the key facts, dates and
which organisations say what. After the answer, end with EXACTLY these three lines:

STANCE: supports | refutes | mixed | insufficient
CONFIDENCE: a number from 0 to 100
SUMMARY: one sentence answering the question

STANCE means: does the evidence for YOUR question support the original claim, refute it,
show a mix, or is there not enough evidence?"""


def _findings_for_judge(findings: list[dict]) -> str:
    blocks = []
    for f in sorted(findings, key=lambda x: x.get("index", 0)):
        domains = sorted({s.get("title", "") for s in f.get("sources", []) if s.get("title")})
        blocks.append(
            f"Finding {f.get('index', 0) + 1}\n"
            f"Question: {f.get('question', '')}\n"
            f"Stance: {f.get('stance', 'insufficient')} (confidence {f.get('confidence', 0)})\n"
            f"Summary: {f.get('summary', '')}\n"
            f"Details: {f.get('answer', '')[:2500]}\n"
            f"Sources used: {', '.join(domains) if domains else 'none'}"
            + ("" if f.get("grounded", True) else "\n(This researcher had NO live web search; treat it as weaker evidence.)")
        )
    return "\n\n".join(blocks)


def judge_prompt(claim: str, findings: list[dict], mode: dict) -> str:
    insight_titles = json.dumps(mode["insight_titles"])
    return f"""Mode: {mode['name']}
How to judge in this mode: {mode['judge_focus']}

Claim:
\"\"\"{claim}\"\"\"

Researcher findings:
{_findings_for_judge(findings)}

Return JSON with:
- verdict: one of TRUE, MOSTLY_TRUE, MIXED, MOSTLY_FALSE, FALSE, UNVERIFIABLE
  (use UNVERIFIABLE when the findings don't contain enough evidence)
- confidence: 0-100, how sure you are of the verdict
- summary: 2-3 plain-language sentences a non-expert understands
- key_evidence: 2-5 short bullet points, each naming the source (e.g. "WHO: ...")
- caveats: 0-3 short limitations or things still unknown
- insights: one item for EACH of these titles, in this order: {insight_titles}
  Each item is {{"title": <the title>, "text": <2-4 sentences>}}"""


if __name__ == "__main__":
    import modes

    mode = modes.get_mode("medical_myths")
    claim = "Drinking turmeric milk every day cures type 2 diabetes."
    print("=== PLANNER ===\n" + planner_prompt(claim, mode))
    print("\n=== RESEARCHER ===\n" + researcher_prompt(claim, mode["fallback_questions"][1], mode))
    fake = [{"index": 0, "question": "Q?", "stance": "refutes", "confidence": 80, "summary": "No trials show a cure.",
             "answer": "Long text...", "sources": [{"title": "nih.gov", "uri": "x"}]}]
    print("\n=== JUDGE ===\n" + judge_prompt(claim, fake, mode))
