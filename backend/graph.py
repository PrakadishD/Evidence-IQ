"""
graph.py - wires the agents together with LangGraph.

  START -> planner -> (Send x3) -> researcher, researcher, researcher -> judge -> END

"Send" is LangGraph's way to say "run this node once per item, in parallel".
The three researchers each add one item to state["findings"]. Because that field
is Annotated[list, operator.add], LangGraph ADDS the lists together instead of
letting the last researcher overwrite the others. That's called a reducer.

Test:  python graph.py      (needs GEMINI_API_KEY; runs one full check, 5 Gemini calls)
"""
import operator
import time
from typing import Annotated, Iterator, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

import agents
import modes


class GraphState(TypedDict, total=False):
    claim: str
    mode: str
    sub_questions: list[str]
    findings: Annotated[list[dict], operator.add]
    result: dict | None
    errors: Annotated[list[str], operator.add]


def fan_out_to_researchers(state: GraphState) -> list[Send]:
    """Called after the planner: one Send per sub-question = 3 parallel researchers."""
    return [
        Send("researcher", {"claim": state["claim"], "mode": state["mode"], "question": q, "index": i})
        for i, q in enumerate(state["sub_questions"])
    ]


def build_graph():
    builder = StateGraph(GraphState)
    builder.add_node("planner", agents.planner_node)
    builder.add_node("researcher", agents.researcher_node)
    builder.add_node("judge", agents.judge_node)

    builder.add_edge(START, "planner")
    builder.add_conditional_edges("planner", fan_out_to_researchers, ["researcher"])
    builder.add_edge("researcher", "judge")   # judge waits for all 3 researchers
    builder.add_edge("judge", END)
    return builder.compile()


GRAPH = build_graph()


def _initial_state(claim: str, mode: str) -> GraphState:
    modes.get_mode(mode)  # raises KeyError early for a bad mode
    return {"claim": claim.strip(), "mode": mode, "sub_questions": [], "findings": [], "result": None, "errors": []}


def run_verification(claim: str, mode: str) -> dict:
    """Run a full check and return a VerifyResult dict."""
    start = time.perf_counter()
    final = GRAPH.invoke(_initial_state(claim, mode))
    result = final["result"]
    result["elapsed_seconds"] = round(time.perf_counter() - start, 2)
    return result


def stream_verification(claim: str, mode: str) -> Iterator[tuple[str, dict]]:
    """
    Run a check and yield (event_name, data) as each agent finishes:
      ("planner", {"sub_questions": [...]})
      ("finding", Finding dict)   x3, in the order they finish
      ("result",  VerifyResult dict)
    api.py turns these into Server-Sent Events.
    """
    start = time.perf_counter()
    for update in GRAPH.stream(_initial_state(claim, mode), stream_mode="updates"):
        # update looks like {"planner": {...changes...}} - one node per update
        for node_name, changes in update.items():
            changes = changes or {}
            if node_name == "planner":
                yield "planner", {"sub_questions": changes.get("sub_questions", [])}
            elif node_name == "researcher":
                for finding in changes.get("findings", []):
                    yield "finding", finding
            elif node_name == "judge":
                result = changes["result"]
                result["elapsed_seconds"] = round(time.perf_counter() - start, 2)
                yield "result", result


if __name__ == "__main__":
    claim = "Drinking hot water every 15 minutes kills the coronavirus."
    print(f"Checking: {claim}\n")
    for event, data in stream_verification(claim, "whatsapp_shield"):
        if event == "planner":
            print("Planner questions:", *data["sub_questions"], sep="\n  - ")
        elif event == "finding":
            print(f"Researcher {data['index'] + 1} done: {data['stance']} ({len(data['sources'])} sources)")
        else:
            print(f"\nVERDICT: {data['judge']['verdict']}  |  strength {data['strength']['score']}/100 "
                  f"({data['strength']['label']})  |  {data['elapsed_seconds']}s")
            print(data["judge"]["summary"])
            if data["errors"]:
                print("Errors:", data["errors"])
