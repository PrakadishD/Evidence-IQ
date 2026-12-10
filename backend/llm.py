"""
llm.py - the ONE place that talks to Gemini.

Every agent calls generate_json() or generate_grounded(), and both of those go
through call_gemini(), which retries with exponential backoff when Google says
"too many requests" (429) or has a server hiccup (500/503).

Exponential backoff = wait 2s, then 4s, then 8s, then 16s between tries, plus a
small random "jitter" so many requests don't all retry at the same instant.

Three kinds of calls (JSON mode and search are never mixed, see SPEC section 4):
  generate_json      -> JSON mode, NO Google Search
  generate_grounded  -> Google Search grounding, NO JSON mode; sources come from
                        grounding metadata, not from the model's text
  generate_text      -> plain text, no search (the fallback when search has no quota)

Test:  python llm.py      (needs GEMINI_API_KEY in .env; makes 2 real calls)
"""
import random
import threading
import time
from typing import Any

from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

import config
import json_utils

RETRYABLE_CODES = {429, 500, 503}

_client: genai.Client | None = None
_client_lock = threading.Lock()

# When a search call fails with 429 (e.g. a free-tier key with no search quota), we
# remember the time and skip search for a while instead of waiting on retries every time.
_search_blocked_until = 0.0


def get_client() -> genai.Client:
    """Create the Gemini client once (lazily) and reuse it. The key comes from the environment."""
    global _client
    if _client is None:
        with _client_lock:
            if _client is None:
                _client = genai.Client(api_key=config.require_api_key())
    return _client


def _backoff_seconds(attempt: int) -> float:
    """attempt 1 -> ~2s, 2 -> ~4s, 3 -> ~8s, 4 -> ~16s (plus 0-1s jitter)."""
    return (2 ** attempt) + random.uniform(0, 1)


def call_gemini(model: str, contents: Any, config_obj: types.GenerateContentConfig) -> types.GenerateContentResponse:
    """
    The only function that calls client.models.generate_content.
    Retries on 429/500/503; any other API error (400 bad request, 403 bad key...) is raised at once.
    """
    client = get_client()
    last_error: Exception | None = None
    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            return client.models.generate_content(model=model, contents=contents, config=config_obj)
        except errors.APIError as exc:
            last_error = exc
            code = getattr(exc, "code", None)
            if code not in RETRYABLE_CODES or attempt == config.MAX_RETRIES:
                raise
            wait = _backoff_seconds(attempt)
            print(f"[llm] Gemini returned {code} on attempt {attempt}/{config.MAX_RETRIES}; retrying in {wait:.1f}s")
            time.sleep(wait)
    # Only reachable if MAX_RETRIES < 1, which config prevents.
    raise RuntimeError(f"Gemini call failed: {last_error}")


def _response_text(response: Any) -> str:
    """Get the text out of a response without crashing if parts are missing."""
    try:
        text = response.text
        if text:
            return text
    except Exception:
        pass
    # Fall back to joining the text parts by hand.
    try:
        parts = response.candidates[0].content.parts or []
        return "".join(getattr(p, "text", "") or "" for p in parts)
    except Exception:
        return ""


def generate_json(prompt: str, schema: type[BaseModel], model: str, system: str | None = None,
                  temperature: float = 0.2) -> dict | None:
    """
    Ask Gemini for JSON that matches `schema` (a Pydantic class).
    Returns a dict that passed validation, or None if anything went wrong. Never raises
    on a bad reply; API errors that aren't retryable are raised so the caller can log them.
    """
    cfg = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=schema,
        temperature=temperature,
        system_instruction=system,
    )
    response = call_gemini(model, prompt, cfg)
    data = json_utils.safe_parse_json(_response_text(response))
    if not isinstance(data, dict):
        return None
    try:
        return schema.model_validate(data).model_dump()
    except ValidationError:
        return None


def _extract_grounding(response: Any) -> tuple[list[dict], list[str]]:
    """Pull source links and search queries from grounding metadata. Every step is None-safe."""
    sources: list[dict] = []
    queries: list[str] = []
    try:
        candidates = getattr(response, "candidates", None) or []
        if not candidates:
            return sources, queries
        meta = getattr(candidates[0], "grounding_metadata", None)
        if meta is None:
            return sources, queries
        for chunk in getattr(meta, "grounding_chunks", None) or []:
            web = getattr(chunk, "web", None)
            uri = getattr(web, "uri", None) if web else None
            if not uri:
                continue
            title = getattr(web, "title", None) or getattr(web, "domain", None) or uri
            sources.append({"title": str(title), "uri": str(uri)})
        queries = [str(q) for q in (getattr(meta, "web_search_queries", None) or []) if q]
    except Exception:
        pass
    return sources, queries


def generate_text(prompt: str, model: str, system: str | None = None, temperature: float = 0.2) -> str:
    """A plain text answer: no JSON mode, no Google Search."""
    cfg = types.GenerateContentConfig(temperature=temperature, system_instruction=system)
    return _response_text(call_gemini(model, prompt, cfg))


def search_available() -> bool:
    """False if search is switched off in .env, or it recently failed with 429."""
    return config.ENABLE_SEARCH and time.monotonic() >= _search_blocked_until


def block_search() -> None:
    """Called after a search call runs out of quota: skip search for SEARCH_COOLDOWN_SECONDS."""
    global _search_blocked_until
    _search_blocked_until = time.monotonic() + config.SEARCH_COOLDOWN_SECONDS


def generate_grounded(prompt: str, model: str, system: str | None = None, temperature: float = 0.2) -> dict:
    """
    Ask Gemini with Google Search turned on.
    Returns {"text": str, "sources": [{"title", "uri"}], "search_queries": [str]}.
    """
    cfg = types.GenerateContentConfig(
        tools=[types.Tool(google_search=types.GoogleSearch())],
        temperature=temperature,
        system_instruction=system,
    )
    response = call_gemini(model, prompt, cfg)
    sources, queries = _extract_grounding(response)
    return {"text": _response_text(response), "sources": sources, "search_queries": queries}


if __name__ == "__main__":
    from schemas import PlannerOutput

    print(f"1) JSON call with {config.PLANNER_MODEL} ...")
    plan = generate_json(
        "Split this claim into 3 short questions: 'Honey never spoils.' "
        "Return JSON with a key sub_questions (list of 3 strings).",
        PlannerOutput,
        config.PLANNER_MODEL,
    )
    print("   ->", plan)

    if not config.ENABLE_SEARCH:
        print(f"\n2) ENABLE_SEARCH=false, so a plain call (no sources) with {config.RESEARCH_MODEL} ...")
        print("   ->", generate_text("Does honey ever spoil? Answer in 2 sentences.", config.RESEARCH_MODEL))
        raise SystemExit(0)

    print(f"\n2) Grounded call with {config.RESEARCH_MODEL} ...")
    result = generate_grounded("Does honey ever spoil? Answer in 2 sentences.", config.RESEARCH_MODEL)
    print("   text:", result["text"][:300])
    print("   search queries:", result["search_queries"])
    print("   sources:")
    for s in result["sources"]:
        print(f"     - {s['title']}: {s['uri'][:80]}")
