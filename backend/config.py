"""
config.py - all settings in one place.

Every value comes from an environment variable. We load the `.env` file first
(python-dotenv copies its lines into os.environ), so you can keep your key in
.env during development and in real env vars when deployed.

Test:  python config.py
"""
import os

from dotenv import load_dotenv

# Load backend/.env if it exists. Real environment variables win over .env.
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


def _int_env(name: str, default: int) -> int:
    """Read an integer env var, falling back to the default if it is missing or not a number."""
    raw = os.getenv(name, "").strip()
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()

PLANNER_MODEL: str = os.getenv("PLANNER_MODEL", "").strip() or "gemini-3.5-flash-lite"
RESEARCH_MODEL: str = os.getenv("RESEARCH_MODEL", "").strip() or "gemini-3.8-flash"
JUDGE_MODEL: str = os.getenv("JUDGE_MODEL", "").strip() or "gemini-3.8-flash"

MAX_RETRIES: int = max(1, _int_env("MAX_RETRIES", 5))

# Google Search grounding needs a paid (billing-enabled) Gemini key. Set ENABLE_SEARCH=false
# to skip it: researchers then answer from the model's own knowledge, with no web sources.
ENABLE_SEARCH: bool = os.getenv("ENABLE_SEARCH", "true").strip().lower() not in {"false", "0", "no", "off"}

# If a search call fails with 429 (no quota), stop trying search for this many seconds.
SEARCH_COOLDOWN_SECONDS: int = max(0, _int_env("SEARCH_COOLDOWN_SECONDS", 600))

ALLOWED_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

# Lower temperature = more predictable answers. The judge should be the most consistent.
PLANNER_TEMPERATURE = 0.3
RESEARCH_TEMPERATURE = 0.2
JUDGE_TEMPERATURE = 0.1

# Claim length limits (characters), used by schemas.VerifyRequest.
CLAIM_MIN_CHARS = 10
CLAIM_MAX_CHARS = 2000


class MissingAPIKeyError(RuntimeError):
    """Raised when code needs Gemini but GEMINI_API_KEY is not set."""


def require_api_key() -> str:
    """Return the key, or stop with a clear message telling you how to fix it."""
    if not GEMINI_API_KEY:
        raise MissingAPIKeyError(
            "GEMINI_API_KEY is not set. Copy backend/.env.example to backend/.env "
            "and paste your key from https://aistudio.google.com/apikey"
        )
    return GEMINI_API_KEY


if __name__ == "__main__":
    print("Planner model :", PLANNER_MODEL)
    print("Research model:", RESEARCH_MODEL)
    print("Judge model   :", JUDGE_MODEL)
    print("Max retries   :", MAX_RETRIES)
    print("Google Search :", "on" if ENABLE_SEARCH else "OFF (answers will have no web sources)")
    print("Allowed origins:", ALLOWED_ORIGINS)
    # Never print the key itself, only whether it exists.
    print("API key loaded:", "yes" if GEMINI_API_KEY else "NO (copy .env.example to .env and add it)")
