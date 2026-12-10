# EvidenceIQ

**A multi-agent fact-checking app where a planner, three parallel web-grounded researchers and a judge verify any claim with cited sources and a transparent evidence score.**

Paste a claim ("Turmeric milk cures diabetes", a forwarded WhatsApp message, a news headline) and EvidenceIQ:

1. **Planner** splits it into 3 smaller, searchable questions.
2. **3 Researchers** answer them **at the same time**, each using Google Gemini with **Google Search grounding** (live web results, with the real source links).
3. **Judge** reads the findings and returns a **verdict**, the **key evidence**, caveats and mode-specific tips.
4. An **Evidence Strength Score** (0–100) shows how solid the evidence is.

## 6 modes

| Mode | What it's for | Extras from the judge |
|---|---|---|
| 🛡️ WhatsApp Shield | Forwarded messages | Suggested reply, manipulation signs |
| 🩺 Medical Myths | Health claims | What the science says, possible harm |
| 🗳️ Election Watch | Voting, candidates, results | Official source to check, framing notes |
| 🔬 Research Validator | "Scientists found…" claims | Study quality notes, hype check |
| 📰 News Scorer | Headlines and articles | Headline accuracy, bias signals |
| 🔎 Due Diligence | Companies, products, investments | Red flags, documents to request |

## Architecture

```
 Next.js website (frontend/)                 FastAPI + LangGraph (backend/)
┌──────────────────────────┐   POST /api/verify/stream   ┌────────────────────────────────────────┐
│ /            mode cards  │ ──────────────────────────► │            ┌─► researcher 1 ─┐         │
│ /verify/[mode] live view │ ◄── Server-Sent Events ──── │ planner ───┼─► researcher 2 ─┼─► judge │
│ /about       how it works│   planner, finding×3, result│            └─► researcher 3 ─┘         │
└──────────────────────────┘                             └──────────────┬─────────────────────────┘
                                                                        │ every call goes through llm.py
                                                                        ▼ (retry + exponential backoff)
                                                          Google Gemini (+ Google Search grounding)
```

| Agent | Gemini call | Output |
|---|---|---|
| Planner | JSON mode, no search | 3 sub-questions (falls back to mode defaults if the reply is bad) |
| Researcher ×3 | Google Search grounding, **no** JSON mode | Text ending in `STANCE / CONFIDENCE / SUMMARY` lines; sources come from grounding metadata |
| Judge | JSON mode, no search | Verdict, confidence, summary, key evidence, caveats, insights |

Grounding and JSON mode are never used in the same call, and source URLs always come from Google's grounding metadata, never from the model's own text.

### Evidence Strength Score

Plain Python math in `backend/scoring.py`, so every point is explainable:

```
score = 100 × (0.5 × judge confidence
             + 0.3 × share of researchers whose stance matches the verdict
             + 0.2 × min(unique source websites, 6) / 6)

Weak 0–39 · Moderate 40–69 · Strong 70–100
```

If no researcher used live web search, the score is capped at 50, because answers without sources can't be "Strong".

It measures how solid the evidence is, not whether the claim is true. A claim can be **False** with a **Strong** score.

### Reliability

- One Gemini wrapper (`llm.py`) retries 429/500/503 errors with exponential backoff (2s, 4s, 8s, 16s + jitter).
- Tolerant JSON parsing (`json_utils.py`) repairs code fences, chatty text and trailing commas, and never raises.
- Every agent failure becomes a fallback value plus a warning shown in the UI. The app never crashes on a bad model reply.
- If Google Search has no quota, researchers fall back to answering without search, clearly marked "no live search".

## Tech stack

Python · FastAPI · LangGraph · Google Gemini (`google-genai` SDK) · Pydantic · Next.js (App Router) · React · TypeScript · Tailwind CSS

## Run it locally

You need Python 3.11+, Node.js 20+ and a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

**1. Backend** (terminal 1)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then paste your key into .env
uvicorn api:app --reload --port 8000
```

Open http://localhost:8000/docs to try the API in the browser.

> **Free-tier keys:** Google Search grounding is not included in the Gemini free tier (it needs billing turned on; the paid tier includes 5,000 free search prompts a month, see [pricing](https://ai.google.dev/gemini-api/docs/pricing)). Without it, add `ENABLE_SEARCH=false` to `backend/.env`: the researchers then answer from Gemini's own knowledge, with no sources, and the website shows a "no live search" warning. If search is on but returns 429, the app falls back automatically and pauses search for 10 minutes.

**2. Frontend** (terminal 2)

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open http://localhost:3000.

**Command line (no website needed)**

```bash
cd backend
python cli.py --mode medical_myths "Drinking turmeric milk every day cures type 2 diabetes"
```

## Testing each piece

Every backend file can be run on its own. From `backend/` with the virtual environment active:

| File | Command | What you should see |
|---|---|---|
| `config.py` | `python config.py` | Model names and "API key loaded: yes" (the key itself is never printed) |
| `schemas.py` | `python schemas.py` | An example result as JSON, then a rejected too-short claim |
| `json_utils.py` | `python json_utils.py` | 6 messy samples parsed, none crash |
| `llm.py` | `python llm.py` | One JSON call and one grounded call, with source links (uses your key) |
| `modes.py` | `python modes.py` | The 6 modes and "All 6 modes have every key." |
| `prompts.py` | `python prompts.py` | The three prompts for Medical Myths |
| `scoring.py` | `python scoring.py` | Scores for 3 sample cases |
| `agents.py` | `python agents.py` | Planner + one researcher on a sample claim (uses your key) |
| `graph.py` | `python graph.py` | A full check with verdict and score (uses your key, 5 Gemini calls) |
| `cli.py` | `python cli.py --mode whatsapp_shield "Drinking hot water every 15 minutes kills the virus"` | A readable verdict, sources and score |
| `api.py` | `uvicorn api:app --reload --port 8000` | Try `/api/verify` at http://localhost:8000/docs |
| `test_core.py` | `pytest -q` | All tests pass. They use fake Gemini replies, so no key or quota is needed |

Frontend (from `frontend/`): `npx tsc --noEmit` (type check), `npm run lint`, `npm run build`.

## Project layout

```
backend/            Python, flat on purpose (every file imported as `import llm`, no packages)
  config.py         settings from environment variables
  schemas.py        Pydantic data shapes
  json_utils.py     tolerant JSON + labeled-line parsing
  llm.py            the only place Gemini is called (retry/backoff, grounding sources)
  modes.py          the 6 modes as data
  prompts.py        prompt builders
  scoring.py        evidence strength score
  agents.py         planner, researcher and judge nodes
  graph.py          LangGraph wiring + streaming
  cli.py            terminal interface
  api.py            FastAPI endpoints (JSON + Server-Sent Events)
  test_core.py      offline tests
frontend/           Next.js App Router (folders = URLs)
  app/page.tsx                 home, a Server Component that fetches the modes
  app/verify/[mode]/page.tsx   dynamic route, Client Component reading the live stream
  app/about/page.tsx           static explainer page
  components/                  ModeCard, ClaimForm, AgentProgress, VerdictCard, EvidenceList
  lib/                         API client and TypeScript types
```

## Limitations

- Uses AI and web search, so it can be wrong. Always open the sources.
- Source links are Google grounding redirect links; the visible label is the site's domain.
- Not medical, legal or financial advice.
