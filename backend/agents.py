"""
agents.py - the three kinds of agent, written as LangGraph "nodes".

A node is just a function: it receives the current state (a dict) and returns
the parts of the state it wants to change. LangGraph merges that into the state.

  planner_node    -> {"sub_questions": [...]}
  researcher_node -> {"findings": [one Finding]}   (runs 3 times in parallel)
  judge_node      -> {"result": VerifyResult dict}

No node ever raises: a failure becomes a fallback value plus a message in "errors".

Test:  python agents.py     (needs GEMINI_API_KEY; runs the planner + 1 researcher)
"""
import traceback

import config
import json_utils
import llm
import modes
import prompts
import scoring
from schemas import JudgeOutput, PlannerOutput, fallback_judge


def _short_error(exc: Exception) -> str:
    """A one-line error message that is safe to show in the UI (no stack trace)."""
    code = getattr(exc, "code", None)
    name = type(exc).__name__
    message = str(exc).splitlines()[0][:200] if str(exc) else ""
    return f"{name}{f' {code}' if code else ''}: {message}"


def clean_questions(raw: list | None, fallbacks: list[str]) -> list[str]:
    """Make sure we have exactly 3 non-empty, distinct questions."""
    questions: list[str] = []
    for q in raw or []:
        q = " ".join(str(q).split())
        if q and q.lower() not in {x.lower() for x in questions}:
            questions.append(q)
    for fb in fallbacks:
        if len(questions) >= 3:
            break
        if fb.lower() not in {x.lower() for x in questions}:
            questions.append(fb)
    return questions[:3]


# ---------------------------------------------------------------- planner
def planner_node(state: dict) -> dict:
    mode = modes.get_mode(state["mode"])
    errors: list[str] = []
    raw_questions = None
    try:
        data = llm.generate_json(
            prompts.planner_prompt(state["claim"], mode),
            PlannerOutput,
            config.PLANNER_MODEL,
            system=prompts.PLANNER_SYSTEM,
            temperature=config.PLANNER_TEMPERATURE,
        )
        if data:
            raw_questions = data.get("sub_questions")
        else:
            errors.append("Planner returned unreadable output; used default questions.")
    except Exception as exc:
        errors.append(f"Planner failed ({_short_error(exc)}); used default questions.")

    questions = clean_questions(raw_questions, mode["fallback_questions"])
    return {"sub_questions": questions, "errors": errors}


# ---------------------------------------------------------------- researcher
def _research_with_search(claim: str, question: str, mode: dict) -> dict:
    result = llm.generate_grounded(
        prompts.researcher_prompt(claim, question, mode, grounded=True),
        config.RESEARCH_MODEL,
        system=prompts.RESEARCHER_SYSTEM,
        temperature=config.RESEARCH_TEMPERATURE,
    )
    return {**result, "grounded": True}


def _research_without_search(claim: str, question: str, mode: dict) -> dict:
    text = llm.generate_text(
        prompts.researcher_prompt(claim, question, mode, grounded=False),
        config.RESEARCH_MODEL,
        system=prompts.RESEARCHER_NO_SEARCH_SYSTEM,
        temperature=config.RESEARCH_TEMPERATURE,
    )
    return {"text": text, "sources": [], "search_queries": [], "grounded": False}


def researcher_node(state: dict) -> dict:
    """state here is the small payload from Send(): claim, mode, question, index."""
    mode = modes.get_mode(state["mode"])
    index = state.get("index", 0)
    question = state["question"]
    errors: list[str] = []
    try:
        result = None
        if llm.search_available():
            try:
                result = _research_with_search(state["claim"], question, mode)
            except llm.errors.APIError as exc:
                if getattr(exc, "code", None) != 429:
                    raise
                # No search quota (free-tier keys have none): remember it and answer without search.
                llm.block_search()
                errors.append(f"Researcher {index + 1}: Google Search quota unavailable (429), answered without live sources.")
        if result is None:
            result = _research_without_search(state["claim"], question, mode)

        parsed = json_utils.parse_labeled_lines(result["text"])
        finding = {
            "index": index,
            "question": question,
            "answer": parsed["body"] or result["text"],
            "stance": parsed["stance"],
            "confidence": parsed["confidence"],
            "summary": parsed["summary"] or "No summary given.",
            "sources": result["sources"],
            "search_queries": result["search_queries"],
            "grounded": result["grounded"],
        }
        return {"findings": [finding], "errors": errors}
    except Exception as exc:
        finding = {
            "index": index,
            "question": question,
            "answer": "",
            "stance": "error",
            "confidence": 0,
            "summary": "This researcher could not complete its search.",
            "sources": [],
            "search_queries": [],
            "grounded": False,
        }
        return {"findings": [finding], "errors": errors + [f"Researcher {index + 1} failed ({_short_error(exc)})."]}


# ---------------------------------------------------------------- judge
def _dedupe_sources(findings: list[dict]) -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for f in sorted(findings, key=lambda x: x.get("index", 0)):
        for s in f.get("sources", []):
            if s.get("uri") and s["uri"] not in seen:
                seen.add(s["uri"])
                out.append(s)
    return out


def judge_node(state: dict) -> dict:
    mode = modes.get_mode(state["mode"])
    findings = sorted(state.get("findings", []), key=lambda f: f.get("index", 0))
    errors: list[str] = []

    usable = [f for f in findings if f.get("stance") != "error"]
    if not usable:
        judge = fallback_judge("All researchers failed, so there was no evidence to judge.").model_dump()
        errors.append("Judge skipped: no usable findings.")
    else:
        judge = None
        try:
            judge = llm.generate_json(
                prompts.judge_prompt(state["claim"], findings, mode),
                JudgeOutput,
                config.JUDGE_MODEL,
                system=prompts.JUDGE_SYSTEM,
                temperature=config.JUDGE_TEMPERATURE,
            )
            if judge is None:
                errors.append("Judge returned unreadable output.")
        except Exception as exc:
            errors.append(f"Judge failed ({_short_error(exc)}).")
        if judge is None:
            judge = fallback_judge("The judge step failed.").model_dump()

    if usable and not any(f.get("grounded", True) for f in usable):
        errors.append("No live web search was used (search quota unavailable or ENABLE_SEARCH=false), "
                      "so this result has no sources. Treat it as a rough guide only.")

    judge["confidence"] = max(0, min(100, int(judge.get("confidence", 0))))
    strength = scoring.compute_strength(judge["verdict"], judge["confidence"], findings)

    result = {
        "claim": state["claim"],
        "mode": state["mode"],
        "sub_questions": state.get("sub_questions", []),
        "findings": findings,
        "judge": judge,
        "strength": strength,
        "all_sources": _dedupe_sources(findings),
        "errors": list(state.get("errors", [])) + errors,
        "elapsed_seconds": 0.0,  # filled in by graph.py, which knows the start time
    }
    return {"result": result, "errors": errors}


if __name__ == "__main__":
    claim = "Drinking hot water every 15 minutes kills the coronavirus."
    state = {"claim": claim, "mode": "whatsapp_shield"}
    try:
        plan = planner_node(state)
        print("Planner:", plan)
        first = researcher_node({**state, "question": plan["sub_questions"][0], "index": 0})
        f = first["findings"][0]
        print(f"\nResearcher 1: stance={f['stance']} confidence={f['confidence']}")
        print("Summary:", f["summary"])
        print("Sources:", [s["title"] for s in f["sources"]])
        print("Errors:", plan["errors"] + first["errors"])
    except Exception:
        traceback.print_exc()
