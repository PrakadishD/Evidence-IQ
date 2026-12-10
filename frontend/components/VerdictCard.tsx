// components/VerdictCard.tsx - the final answer: verdict badge, summary, strength meter, extras.

import type { Verdict, VerifyResult } from "@/lib/types";

const VERDICT_STYLES: Record<Verdict, { label: string; className: string }> = {
  TRUE: { label: "True", className: "bg-green-600 text-white" },
  MOSTLY_TRUE: { label: "Mostly true", className: "bg-green-500 text-white" },
  MIXED: { label: "Mixed", className: "bg-amber-500 text-white" },
  MOSTLY_FALSE: { label: "Mostly false", className: "bg-orange-600 text-white" },
  FALSE: { label: "False", className: "bg-red-600 text-white" },
  UNVERIFIABLE: { label: "Unverifiable", className: "bg-slate-500 text-white" },
};

const STRENGTH_COLOURS = { Weak: "bg-red-500", Moderate: "bg-amber-500", Strong: "bg-green-600" };

function percent(x: number) {
  return `${Math.round(x * 100)}%`;
}

export default function VerdictCard({ result, disclaimer }: { result: VerifyResult; disclaimer?: string | null }) {
  const { judge, strength } = result;
  const verdict = VERDICT_STYLES[judge.verdict] ?? VERDICT_STYLES.UNVERIFIABLE;
  const usable = result.findings.filter((f) => f.stance !== "error");
  const noLiveSearch = usable.length > 0 && usable.every((f) => !f.grounded);

  return (
    <section className="flex flex-col gap-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex flex-wrap items-center gap-4">
        <span className={`rounded-full px-5 py-2 text-xl font-bold ${verdict.className}`}>{verdict.label}</span>
        <span className="text-sm text-slate-500">
          Judge confidence {judge.confidence}% · checked in {result.elapsed_seconds}s
        </span>
      </div>

      {noLiveSearch && (
        <p className="rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
          Live web search was not available for this check, so these answers come from the AI&apos;s own knowledge
          and have no sources. Treat it as a rough guide only.
        </p>
      )}

      <p className="text-lg leading-relaxed">{judge.summary}</p>

      {/* Evidence strength meter */}
      <div className="rounded-xl bg-slate-50 p-4">
        <div className="mb-2 flex items-baseline justify-between">
          <span className="font-semibold">Evidence strength</span>
          <span className="text-2xl font-bold">
            {strength.score}
            <span className="text-sm font-normal text-slate-500">/100 · {strength.label}</span>
          </span>
        </div>
        <div className="h-3 w-full overflow-hidden rounded-full bg-slate-200">
          <div
            className={`h-full rounded-full ${STRENGTH_COLOURS[strength.label]}`}
            style={{ width: `${strength.score}%` }}
          />
        </div>
        <p className="mt-3 text-xs text-slate-600">
          50% judge confidence ({strength.judge_confidence}%) + 30% researcher agreement ({percent(strength.agreement)})
          + 20% source coverage ({percent(strength.source_coverage)}). This measures how solid the evidence is, not
          whether the claim is true.
        </p>
      </div>

      {judge.key_evidence.length > 0 && (
        <div>
          <h3 className="mb-2 font-semibold">Key evidence</h3>
          <ul className="list-disc space-y-1 pl-5 text-slate-700">
            {judge.key_evidence.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      {judge.insights.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2">
          {judge.insights.map((insight, i) => (
            <div key={i} className="rounded-xl border border-indigo-100 bg-indigo-50 p-4">
              <h3 className="mb-1 font-semibold text-indigo-900">{insight.title}</h3>
              <p className="whitespace-pre-line text-sm text-indigo-950">{insight.text}</p>
            </div>
          ))}
        </div>
      )}

      {judge.caveats.length > 0 && (
        <div>
          <h3 className="mb-2 font-semibold">Caveats</h3>
          <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600">
            {judge.caveats.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      {result.errors.length > 0 && (
        <details className="rounded-xl bg-amber-50 p-3 text-sm text-amber-900">
          <summary className="cursor-pointer font-medium">{result.errors.length} warning(s) during the check</summary>
          <ul className="mt-2 list-disc pl-5">
            {result.errors.map((e, i) => (
              <li key={i}>{e}</li>
            ))}
          </ul>
        </details>
      )}

      {disclaimer && <p className="text-xs italic text-slate-500">{disclaimer}</p>}
    </section>
  );
}
