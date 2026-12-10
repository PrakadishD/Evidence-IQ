"""
test_core.py - automatic tests that need NO API key and make NO Gemini calls.

pytest finds every function whose name starts with test_ and runs it.
Gemini is replaced with fake functions ("mocking") so tests are free and fast.

Test:  pytest -q
"""
import time

import pytest
from fastapi.testclient import TestClient

import agents
import api
import config
import graph
import json_utils
import llm
import modes
import scoring


# ---------------------------------------------------------------- json_utils
@pytest.mark.parametrize("text, expected", [
    ('{"a": 1}', {"a": 1}),
    ('```json\n{"a": 1}\n```', {"a": 1}),
    ('Here you go: {"a": 1} thanks', {"a": 1}),
    ('{"a": [1, 2,],}', {"a": [1, 2]}),
])
def test_safe_parse_json_repairs(text, expected):
    assert json_utils.safe_parse_json(text) == expected


@pytest.mark.parametrize("bad", [None, "", "not json", "{broken", 12345, "{'single': 'quotes'}"])
def test_safe_parse_json_never_raises(bad):
    assert json_utils.safe_parse_json(bad) is None


def test_labeled_lines_messy():
    text = "Body.\n**Stance:** REFUTES\nconfidence: 0.9\n- Summary = It's false."
    out = json_utils.parse_labeled_lines(text)
    assert out == {"stance": "refutes", "confidence": 90, "summary": "It's false.", "body": "Body."}


def test_labeled_lines_defaults():
    out = json_utils.parse_labeled_lines("First sentence. Second one.")
    assert out["stance"] == "insufficient"
    assert out["confidence"] == 50
    assert out["summary"] == "First sentence."


def test_labeled_lines_clamps_confidence():
    assert json_utils.parse_labeled_lines("CONFIDENCE: 250")["confidence"] == 100


# ---------------------------------------------------------------- scoring
def _src(*names):
    return [{"title": n, "uri": f"https://{n}/x"} for n in names]


def test_score_strong():
    findings = [{"stance": "refutes", "sources": _src("a.com", "b.com")} for _ in range(3)]
    s = scoring.compute_strength("FALSE", 100, findings)
    # 0.5*1 + 0.3*1 + 0.2*(2/6) = 0.8667
    assert s["score"] == 87 and s["label"] == "Strong"


def test_score_all_errors():
    s = scoring.compute_strength("UNVERIFIABLE", 0, [{"stance": "error", "sources": []}] * 3)
    assert s["score"] == 0 and s["label"] == "Weak"


def test_score_ignores_error_findings_in_agreement():
    findings = [{"stance": "supports", "sources": []}, {"stance": "error", "sources": []}]
    assert scoring.compute_strength("TRUE", 50, findings)["agreement"] == 1.0


def test_score_capped_without_live_search():
    findings = [{"stance": "refutes", "sources": [], "grounded": False}] * 3
    s = scoring.compute_strength("FALSE", 100, findings)
    assert s["score"] == 50 and s["label"] == "Moderate"


def test_labels():
    assert [scoring.label_for(x) for x in (0, 39, 40, 69, 70, 100)] == \
        ["Weak", "Weak", "Moderate", "Moderate", "Strong", "Strong"]


# ---------------------------------------------------------------- modes
def test_six_valid_modes():
    assert len(modes.MODES) == 6
    assert modes.validate_modes() == []


def test_public_modes_hide_prompts():
    for m in modes.public_modes():
        assert set(m) == {"id", "name", "tagline", "icon", "input_hint", "disclaimer"}


def test_clean_questions_pads_and_trims():
    fb = ["F1?", "F2?", "F3?"]
    assert agents.clean_questions(["A?", "a?", " "], fb) == ["A?", "F1?", "F2?"]
    assert agents.clean_questions(["1", "2", "3", "4"], fb) == ["1", "2", "3"]
    assert agents.clean_questions(None, fb) == fb


# ---------------------------------------------------------------- llm retry
class FakeAPIError(llm.errors.APIError):
    def __init__(self, code):  # skip the real constructor, which needs an HTTP response
        self.code = code
        Exception.__init__(self, f"fake {code}")


class FakeModels:
    def __init__(self, failures):
        self.failures = list(failures)
        self.calls = 0

    def generate_content(self, **kwargs):
        self.calls += 1
        if self.failures:
            raise FakeAPIError(self.failures.pop(0))
        return "ok"


class FakeClient:
    def __init__(self, failures):
        self.models = FakeModels(failures)


def test_call_gemini_retries_then_succeeds(monkeypatch):
    client = FakeClient([429, 503])
    monkeypatch.setattr(llm, "get_client", lambda: client)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    assert llm.call_gemini("m", "hi", None) == "ok"
    assert client.models.calls == 3


def test_call_gemini_no_retry_on_400(monkeypatch):
    client = FakeClient([400])
    monkeypatch.setattr(llm, "get_client", lambda: client)
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    with pytest.raises(llm.errors.APIError):
        llm.call_gemini("m", "hi", None)
    assert client.models.calls == 1


def test_grounding_extraction_is_none_safe():
    class Obj:
        def __init__(self, **kw):
            self.__dict__.update(kw)
    resp = Obj(candidates=[Obj(grounding_metadata=Obj(
        grounding_chunks=[Obj(web=Obj(uri="https://r/1", title="who.int")), Obj(web=None), Obj(web=Obj(uri=None))],
        web_search_queries=None))])
    assert llm._extract_grounding(resp) == ([{"title": "who.int", "uri": "https://r/1"}], [])
    assert llm._extract_grounding(Obj(candidates=None)) == ([], [])


# ---------------------------------------------------------------- full graph with fake Gemini
@pytest.fixture
def fake_gemini(monkeypatch):
    def fake_json(prompt, schema, model, system=None, temperature=0.2):
        if schema.__name__ == "PlannerOutput":
            return {"sub_questions": ["Q1?", "Q2?", "Q3?"]}
        return {"verdict": "FALSE", "confidence": 80, "summary": "False.", "key_evidence": ["x"],
                "caveats": [], "insights": [{"title": "Suggested reply", "text": "t"}]}

    def fake_grounded(prompt, model, system=None, temperature=0.2):
        time.sleep(0.3)
        if "Q2?" in prompt:
            raise RuntimeError("search down")
        return {"text": "Evidence.\nSTANCE: refutes\nCONFIDENCE: 90\nSUMMARY: No.",
                "sources": [{"title": "who.int", "uri": "https://r/1"}], "search_queries": ["q"]}

    monkeypatch.setattr(llm, "generate_json", fake_json)
    monkeypatch.setattr(llm, "generate_grounded", fake_grounded)
    monkeypatch.setattr(llm, "_search_blocked_until", 0.0)
    monkeypatch.setattr(config, "GEMINI_API_KEY", "test-key")


def test_graph_runs_researchers_in_parallel(fake_gemini):
    start = time.perf_counter()
    result = graph.run_verification("Hot water kills the virus", "medical_myths")
    assert time.perf_counter() - start < 0.8  # 3 x 0.3s would be 0.9s if run one after another
    assert [f["index"] for f in result["findings"]] == [0, 1, 2]
    assert result["findings"][1]["stance"] == "error"
    assert result["judge"]["verdict"] == "FALSE"
    assert any("Researcher 2 failed" in e for e in result["errors"])
    api.VerifyResult.model_validate(result)  # matches the schema


def test_api_endpoints(fake_gemini):
    client = TestClient(api.app)
    assert client.get("/api/health").json() == {"status": "ok"}
    assert len(client.get("/api/modes").json()) == 6
    assert client.post("/api/verify", json={"claim": "short", "mode": "medical_myths"}).status_code == 400
    assert client.post("/api/verify", json={"claim": "A long enough claim", "mode": "nope"}).status_code == 400
    ok = client.post("/api/verify", json={"claim": "A long enough claim", "mode": "news_scorer"})
    assert ok.status_code == 200 and ok.json()["judge"]["verdict"] == "FALSE"


def test_api_stream(fake_gemini):
    client = TestClient(api.app)
    with client.stream("POST", "/api/verify/stream", json={"claim": "A long enough claim", "mode": "due_diligence"}) as r:
        body = "".join(r.iter_text())
    events = [line[len("event: "):] for line in body.splitlines() if line.startswith("event: ")]
    assert events[0] == "planner" and events.count("finding") == 3 and events[-1] == "result"


# ---------------------------------------------------------------- no-search fallback
@pytest.fixture
def no_quota_gemini(monkeypatch):
    calls = {"grounded": 0, "text": 0}

    def fake_json(prompt, schema, model, system=None, temperature=0.2):
        if schema.__name__ == "PlannerOutput":
            return {"sub_questions": ["Q1?", "Q2?", "Q3?"]}
        return {"verdict": "FALSE", "confidence": 60, "summary": "Probably false.", "key_evidence": ["x"],
                "caveats": [], "insights": []}

    def fake_grounded(prompt, model, system=None, temperature=0.2):
        calls["grounded"] += 1
        raise FakeAPIError(429)

    def fake_text(prompt, model, system=None, temperature=0.2):
        calls["text"] += 1
        assert "cannot search the web" in prompt
        return "From memory.\nSTANCE: refutes\nCONFIDENCE: 70\nSUMMARY: Unlikely."

    monkeypatch.setattr(llm, "generate_json", fake_json)
    monkeypatch.setattr(llm, "generate_grounded", fake_grounded)
    monkeypatch.setattr(llm, "generate_text", fake_text)
    monkeypatch.setattr(llm, "_search_blocked_until", 0.0)
    monkeypatch.setattr(config, "GEMINI_API_KEY", "test-key")
    return calls


def test_search_429_falls_back_to_plain_answer(no_quota_gemini):
    result = graph.run_verification("Hot water kills the virus", "medical_myths")
    assert all(f["stance"] == "refutes" and not f["grounded"] and f["sources"] == [] for f in result["findings"])
    assert no_quota_gemini["text"] == 3
    assert any("No live web search" in e for e in result["errors"])
    assert not llm.search_available()  # search is paused after the 429
    api.VerifyResult.model_validate(result)


def test_enable_search_false_skips_search(no_quota_gemini, monkeypatch):
    monkeypatch.setattr(config, "ENABLE_SEARCH", False)
    result = graph.run_verification("Hot water kills the virus", "medical_myths")
    assert no_quota_gemini["grounded"] == 0 and no_quota_gemini["text"] == 3
    assert result["strength"]["source_coverage"] == 0.0
