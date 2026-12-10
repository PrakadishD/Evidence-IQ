"""
cli.py - check a claim from the terminal (handy for testing without the website).

Usage:
  python cli.py --mode medical_myths "Turmeric milk cures diabetes"
  python cli.py --list-modes

Test:  python cli.py --mode whatsapp_shield "Drinking hot water every 15 minutes kills the virus"
"""
import argparse
import sys
import textwrap

import config
import graph
import modes

VERDICT_ICONS = {
    "TRUE": "✅", "MOSTLY_TRUE": "☑️", "MIXED": "⚖️",
    "MOSTLY_FALSE": "⚠️", "FALSE": "❌", "UNVERIFIABLE": "❓",
}
STANCE_ICONS = {"supports": "👍", "refutes": "👎", "mixed": "↔️", "insufficient": "…", "error": "💥"}


def wrap(text: str, indent: str = "   ") -> str:
    return textwrap.fill(text, width=90, initial_indent=indent, subsequent_indent=indent)


def main() -> int:
    parser = argparse.ArgumentParser(description="EvidenceIQ: verify a claim with AI agents.")
    parser.add_argument("claim", nargs="?", help="The claim to check (in quotes)")
    parser.add_argument("--mode", default=modes.DEFAULT_MODE, choices=list(modes.MODES), help="Verification mode")
    parser.add_argument("--list-modes", action="store_true", help="Show all modes and exit")
    args = parser.parse_args()

    if args.list_modes:
        for mode_id, m in modes.MODES.items():
            print(f"{m['icon']}  {mode_id:<20} {m['tagline']}")
        return 0
    if not args.claim or len(args.claim.strip()) < config.CLAIM_MIN_CHARS:
        parser.error(f"Please give a claim of at least {config.CLAIM_MIN_CHARS} characters.")
    try:
        config.require_api_key()
    except config.MissingAPIKeyError as exc:
        print(f"Error: {exc}")
        return 1

    mode = modes.MODES[args.mode]
    print(f"\n{mode['icon']}  {mode['name']}\nClaim: {args.claim}\n")

    result = None
    for event, data in graph.stream_verification(args.claim, args.mode):
        if event == "planner":
            print("🧭 Planner split the claim into:")
            for i, q in enumerate(data["sub_questions"], 1):
                print(f"   {i}. {q}")
            print("\n🔍 Researching in parallel...")
        elif event == "finding":
            print(f"   {STANCE_ICONS.get(data['stance'], '?')} Researcher {data['index'] + 1}: "
                  f"{data['stance']} ({data['confidence']}%) - {len(data['sources'])} sources")
        elif event == "result":
            result = data

    if result is None:
        print("No result was produced.")
        return 1

    judge, strength = result["judge"], result["strength"]
    print("\n" + "=" * 90)
    print(f"{VERDICT_ICONS.get(judge['verdict'], '')}  VERDICT: {judge['verdict'].replace('_', ' ')}"
          f"   (judge confidence {judge['confidence']}%)")
    print(f"📊 Evidence strength: {strength['score']}/100 ({strength['label']})  "
          f"agreement {strength['agreement']:.0%}, source coverage {strength['source_coverage']:.0%}")
    print("=" * 90)
    print(wrap(judge["summary"], ""))

    if judge["key_evidence"]:
        print("\nKey evidence:")
        for item in judge["key_evidence"]:
            print(wrap(f"• {item}"))
    if judge["caveats"]:
        print("\nCaveats:")
        for item in judge["caveats"]:
            print(wrap(f"• {item}"))
    for insight in judge["insights"]:
        print(f"\n{insight['title']}:")
        print(wrap(insight["text"]))

    if result["all_sources"]:
        print("\nSources:")
        for s in result["all_sources"]:
            print(f"   - {s['title']}: {s['uri']}")
    if mode["disclaimer"]:
        print(f"\nNote: {mode['disclaimer']}")
    if result["errors"]:
        print("\nWarnings:", *result["errors"], sep="\n   - ")
    print(f"\nDone in {result['elapsed_seconds']}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
