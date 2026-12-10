"""
schemas.py - the shapes of every piece of data in EvidenceIQ.

Pydantic models are Python classes that check their data. If something has the
wrong type, Pydantic raises a clear error instead of letting bad data spread.
The frontend's lib/types.ts mirrors these exactly.

Test:  python schemas.py
"""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

import config

Verdict = Literal["TRUE", "MOSTLY_TRUE", "MIXED", "MOSTLY_FALSE", "FALSE", "UNVERIFIABLE"]
Stance = Literal["supports", "refutes", "mixed", "insufficient", "error"]

VERDICTS: list[str] = ["TRUE", "MOSTLY_TRUE", "MIXED", "MOSTLY_FALSE", "FALSE", "UNVERIFIABLE"]
STANCES: list[str] = ["supports", "refutes", "mixed", "insufficient", "error"]


class VerifyRequest(BaseModel):
    """What the frontend sends: the claim text and which mode to use."""

    claim: str
    mode: str

    @field_validator("claim")
    @classmethod
    def check_claim(cls, value: str) -> str:
        value = value.strip()
        if len(value) < config.CLAIM_MIN_CHARS:
            raise ValueError(f"Claim must be at least {config.CLAIM_MIN_CHARS} characters.")
        if len(value) > config.CLAIM_MAX_CHARS:
            raise ValueError(f"Claim must be at most {config.CLAIM_MAX_CHARS} characters.")
        return value

    @field_validator("mode")
    @classmethod
    def check_mode(cls, value: str) -> str:
        return value.strip()


class PlannerOutput(BaseModel):
    """The planner's answer: 3 smaller questions."""

    sub_questions: list[str]


class Source(BaseModel):
    """One web page Gemini used, taken from grounding metadata."""

    title: str
    uri: str


class Finding(BaseModel):
    """One researcher's answer to one sub-question."""

    index: int
    question: str
    answer: str
    stance: Stance
    confidence: int = Field(ge=0, le=100)
    summary: str
    sources: list[Source] = []
    search_queries: list[str] = []
    grounded: bool = True  # False = answered without Google Search (no quota or ENABLE_SEARCH=false)


class Insight(BaseModel):
    """A mode-specific extra, e.g. 'Suggested reply' or 'Red flags'."""

    title: str
    text: str


class JudgeOutput(BaseModel):
    """The judge's decision. This class is also the JSON schema we give Gemini."""

    verdict: Verdict
    confidence: int
    summary: str
    key_evidence: list[str]
    caveats: list[str]
    insights: list[Insight]


class StrengthScore(BaseModel):
    """How solid the evidence is (not whether the claim is true)."""

    score: int
    label: Literal["Weak", "Moderate", "Strong"]
    judge_confidence: int
    agreement: float
    source_coverage: float


class VerifyResult(BaseModel):
    """Everything the frontend shows at the end of a check."""

    claim: str
    mode: str
    sub_questions: list[str]
    findings: list[Finding]
    judge: JudgeOutput
    strength: StrengthScore
    all_sources: list[Source]
    errors: list[str]
    elapsed_seconds: float


def fallback_judge(reason: str) -> JudgeOutput:
    """Safe judge result used when the judge call fails."""
    return JudgeOutput(
        verdict="UNVERIFIABLE",
        confidence=0,
        summary=f"EvidenceIQ could not reach a verdict. {reason}".strip(),
        key_evidence=[],
        caveats=["The automated judge failed, so no verdict was given."],
        insights=[],
    )


if __name__ == "__main__":
    example = VerifyResult(
        claim="Drinking hot water every 15 minutes kills the virus",
        mode="whatsapp_shield",
        sub_questions=["Q1?", "Q2?", "Q3?"],
        findings=[
            Finding(
                index=0,
                question="Q1?",
                answer="Health agencies say no.",
                stance="refutes",
                confidence=90,
                summary="No evidence hot water kills viruses in the body.",
                sources=[Source(title="who.int", uri="https://example.com/redirect")],
                search_queries=["hot water kills virus"],
            )
        ],
        judge=JudgeOutput(
            verdict="FALSE",
            confidence=92,
            summary="This claim is false.",
            key_evidence=["WHO lists it as a myth."],
            caveats=[],
            insights=[Insight(title="Suggested reply", text="This one is a myth, see who.int")],
        ),
        strength=StrengthScore(score=81, label="Strong", judge_confidence=92, agreement=1.0, source_coverage=0.5),
        all_sources=[Source(title="who.int", uri="https://example.com/redirect")],
        errors=[],
        elapsed_seconds=12.3,
    )
    print(example.model_dump_json(indent=2))
    try:
        VerifyRequest(claim="short", mode="medical_myths")
    except ValueError as exc:
        print("\nValidation works, too-short claim rejected:", exc.errors()[0]["msg"])
