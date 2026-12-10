"""
modes.py - the 6 verification modes.

Each mode is one dictionary with the same keys. The prompts read these fields,
so changing how a mode behaves = editing text here, not code elsewhere.
Adding a 7th mode = adding one more entry.

Test:  python modes.py
"""

REQUIRED_KEYS = [
    "name", "tagline", "icon", "input_hint", "planner_focus", "researcher_focus",
    "judge_focus", "insight_titles", "fallback_questions", "disclaimer",
]

MODES: dict[str, dict] = {
    "whatsapp_shield": {
        "name": "WhatsApp Shield",
        "tagline": "Check forwarded messages before you share them",
        "icon": "🛡️",
        "input_hint": "Paste the forwarded message (any language)",
        "planner_focus": (
            "The input is a forwarded chat message that may be long, emotional or in mixed languages. "
            "First identify the single core factual claim. Question 1: is that core claim true? "
            "Question 2: where did this message originate and has it already been fact-checked? "
            "Question 3: is a number, image, quote or event being used out of context or misattributed?"
        ),
        "researcher_focus": (
            "Prefer professional fact-checkers (Alt News, BOOM Live, PIB Fact Check, AFP Fact Check, "
            "Reuters Fact Check, Snopes) and official government websites. Note if a fact-check already exists."
        ),
        "judge_focus": (
            "Write for a family WhatsApp group: simple, calm, non-judgemental language. "
            "Point out manipulation tactics such as urgency, fake authority or 'forward to everyone'."
        ),
        "insight_titles": ["Suggested reply", "Manipulation signs"],
        "fallback_questions": [
            "Is the main factual claim in this message true?",
            "Has this message or claim already been fact-checked, and where did it come from?",
            "Is any number, image, quote or event in this message used out of context?",
        ],
        "disclaimer": None,
    },
    "medical_myths": {
        "name": "Medical Myths",
        "tagline": "Separate health facts from health fiction",
        "icon": "🩺",
        "input_hint": "Paste a health claim, e.g. 'Turmeric cures diabetes'",
        "planner_focus": (
            "Question 1: what does the claim say the substance, habit or treatment does in the body? "
            "Question 2: what does clinical evidence (trials, systematic reviews) actually show? "
            "Question 3: are there safety risks in believing or acting on this claim?"
        ),
        "researcher_focus": (
            "Prefer WHO, CDC, NIH, PubMed, Cochrane reviews, national health ministries and major hospitals. "
            "Distinguish lab or animal studies from human clinical trials."
        ),
        "judge_focus": (
            "Explain like you are talking to a non-doctor. Weigh systematic reviews and health agencies highest. "
            "Be clear about possible harm."
        ),
        "insight_titles": ["What the science says", "Possible harm"],
        "fallback_questions": [
            "What effect does this claim say the treatment or habit has on the body?",
            "What do clinical trials and systematic reviews show about this claim?",
            "Are there health risks from following this claim?",
        ],
        "disclaimer": "Not medical advice. Talk to a doctor before making health decisions.",
    },
    "election_watch": {
        "name": "Election Watch",
        "tagline": "Verify claims about voting, candidates and results",
        "icon": "🗳️",
        "input_hint": "Paste a claim about an election, voting rule or result",
        "planner_focus": (
            "Question 1: did the stated event or number actually happen? "
            "Question 2: what does the official rule, record or result say? "
            "Question 3: has this claim been debunked or framed misleadingly?"
        ),
        "researcher_focus": (
            "Prefer election commissions, official gazettes, court records and non-partisan fact-checkers. "
            "Avoid partisan sources unless quoting an official record."
        ),
        "judge_focus": (
            "Use strictly neutral wording. Never express an opinion about any party or candidate. "
            "Point to the official source a voter can check."
        ),
        "insight_titles": ["Official source to check", "Framing notes"],
        "fallback_questions": [
            "Did the event or number described in this claim actually happen?",
            "What do official election records or rules say about this?",
            "Has this claim been fact-checked or shown to be misleading?",
        ],
        "disclaimer": "EvidenceIQ is non-partisan. Always confirm with your official election authority.",
    },
    "research_validator": {
        "name": "Research Validator",
        "tagline": "Check if 'scientists found…' is really what they found",
        "icon": "🔬",
        "input_hint": "Paste a claim that cites a study",
        "planner_focus": (
            "Question 1: does the cited study exist and does it actually say this? "
            "Question 2: how strong is the study (sample size, peer review, design, retractions)? "
            "Question 3: does the wider scientific literature agree?"
        ),
        "researcher_focus": (
            "Prefer journal pages, PubMed, Google Scholar listings, university press releases and "
            "Retraction Watch. Note sample size, study design and whether it was peer reviewed."
        ),
        "judge_focus": (
            "Compare the headline claim with what the study really found. Point out hype, "
            "small samples, animal-only results or correlation presented as causation."
        ),
        "insight_titles": ["Study quality notes", "Hype check"],
        "fallback_questions": [
            "Does the study mentioned in this claim exist, and what did it actually find?",
            "How strong is the study's design, sample size and peer review?",
            "Does other published research agree with this finding?",
        ],
        "disclaimer": None,
    },
    "news_scorer": {
        "name": "News Scorer",
        "tagline": "Score a headline or article for accuracy",
        "icon": "📰",
        "input_hint": "Paste a headline or the article text",
        "planner_focus": (
            "Question 1: are the main facts in this story accurate? "
            "Question 2: do other reputable, independent outlets report it the same way? "
            "Question 3: is the headline sensationalised compared with the underlying facts?"
        ),
        "researcher_focus": (
            "Prefer wire services (Reuters, AP, PTI, AFP) and several independent outlets. "
            "Note differences in how outlets report the same event."
        ),
        "judge_focus": (
            "Judge both factual accuracy and framing. Point out loaded or emotional language."
        ),
        "insight_titles": ["Headline accuracy", "Bias / loaded language signals"],
        "fallback_questions": [
            "Are the main facts in this news story accurate?",
            "How do other reputable news outlets report this story?",
            "Does the headline exaggerate what actually happened?",
        ],
        "disclaimer": None,
    },
    "due_diligence": {
        "name": "Due Diligence",
        "tagline": "Check a company, product, person or investment",
        "icon": "🔎",
        "input_hint": "Paste a claim about a company, product, person or investment",
        "planner_focus": (
            "Question 1: is the entity registered and legitimate? "
            "Question 2: are its key claims (revenue, partners, returns, licences) backed by records? "
            "Question 3: are there warnings, lawsuits, complaints or regulator actions against it?"
        ),
        "researcher_focus": (
            "Prefer company registries (e.g. MCA), regulators (SEBI, RBI, SEC, FCA), official filings "
            "and reputable business press. Treat the entity's own marketing as weak evidence."
        ),
        "judge_focus": (
            "Be cautious: missing records are a warning sign. List concrete red flags and documents to ask for."
        ),
        "insight_titles": ["Red flags", "Documents to request"],
        "fallback_questions": [
            "Is this company, product or person registered and legitimate?",
            "Are the key claims (revenue, partners, returns, licences) backed by public records?",
            "Are there regulator warnings, lawsuits or complaints about this entity?",
        ],
        "disclaimer": "Not financial or legal advice.",
    },
}

DEFAULT_MODE = "whatsapp_shield"


def get_mode(mode_id: str) -> dict:
    """Return the mode dict, or raise KeyError with a helpful message."""
    if mode_id not in MODES:
        raise KeyError(f"Unknown mode '{mode_id}'. Valid modes: {', '.join(MODES)}")
    return MODES[mode_id]


def public_modes() -> list[dict]:
    """The fields the frontend needs (no prompt text)."""
    return [
        {
            "id": mode_id,
            "name": m["name"],
            "tagline": m["tagline"],
            "icon": m["icon"],
            "input_hint": m["input_hint"],
            "disclaimer": m["disclaimer"],
        }
        for mode_id, m in MODES.items()
    ]


def validate_modes() -> list[str]:
    """Return a list of problems (empty list = all good)."""
    problems = []
    for mode_id, m in MODES.items():
        for key in REQUIRED_KEYS:
            if key not in m:
                problems.append(f"{mode_id}: missing '{key}'")
        if len(m.get("fallback_questions", [])) != 3:
            problems.append(f"{mode_id}: needs exactly 3 fallback_questions")
        if not m.get("insight_titles"):
            problems.append(f"{mode_id}: needs at least 1 insight title")
    return problems


if __name__ == "__main__":
    for mode_id, m in MODES.items():
        print(f"{m['icon']}  {m['name']:<20} ({mode_id}) - {m['tagline']}")
    problems = validate_modes()
    print("\nAll 6 modes have every key." if not problems and len(MODES) == 6 else f"\nProblems: {problems}")
