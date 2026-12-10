// components/VerdictCard.tsx - the final answer: verdict, summary, strength meter and extras.

import { TriangleAlert } from "lucide-react";
import type { Verdict, VerifyResult } from "@/lib/types";

const VERDICTS: Record<Verdict, { label: string; color: string }> = {
  TRUE: { label: "True", color: "text-true" },
  MOSTLY_TRUE: { label: "Mostly true", color: "text-true" },
  MIXED: { label: "Mixed", color: "text-mixed" },
  MOSTLY_FALSE: { label: "Mostly false", color: "text-false" },
  FALSE: { label: "False", color: "text-false" },
  UNVERIFIABLE: { label: "Unverifiable", color: "text-unknown" },
};

const LABEL_COLOR = { Weak: "text-false", Moderate: "text-mixed", Strong: "text-true" };

function pct(x: number) {
  return Math.round(x * 100);
}

export default function VerdictCard({ result, disclaimer }: { result: VerifyResult; disclaimer?: string | null }) {
  const { judge, strength } = result;
  const verdict = VERDICTS[judge.verdict] ?? VERDICTS.UNVERIFIABLE;
  const usable = result.findings.filter((f) => f.stance !== "error");
  const noLiveSearch = usable.length > 0 && usable.every((f) => !f.grounded);

  const parts = [
    { name: "Judge confidence", value: strength.judge_confidence },
    { name: "Agreement", value: pct(strength.agreement) },
    { name: "Source coverage", value: pct(strength.source_coverage) },
  ];

  return (
    <section className="rise border border-ink bg-card">
      {/* verdict + score */}
      <div className="grid gap-px bg-line md:grid-cols-[1.3fr_1fr]">
        <div className="flex flex-col gap-4 bg-card p-6 sm:p-8">
          <span className="eyebrow">Verdict</span>
          <p className={`font-display font-semibold tracking-tight text-6xl leading-none sm:text-7xl ${verdict.color}`}>{verdict.label}</p>
          <p className="font-mono text-xs text-muted">
            Judge confidence {judge.confidence}% · {result.elapsed_seconds}s
          </p>
        </div>

        <div className="flex flex-col gap-4 bg-card p-6 sm:p-8">
          <span className="eyebrow">Evidence strength</span>
          <p className="flex items-baseline gap-2">
            <span className="font-display font-semibold tracking-tight text-6xl leading-none tabular-nums">{strength.score}</span>
            <span className="font-mono text-xs text-muted">/100</span>
            <span className={`ml-auto font-mono text-xs uppercase tracking-wider ${LABEL_COLOR[strength.label]}`}>
              {strength.label}
            </span>
          </p>
          {/* 10 segments; filled ones are dark */}
          <div className="grid grid-cols-10 gap-1" role="img" aria-label={`Score ${strength.score} out of 100`}>
            {Array.from({ length: 10 }).map((_, i) => (
              <span key={i} className={`h-2 ${i < Math.round(strength.score / 10) ? "bg-ink" : "bg-line"}`} />
            ))}
          </div>
          <dl className="grid grid-cols-3 gap-2 pt-1">
            {parts.map((p) => (
              <div key={p.name}>
                <dt className="text-[0.7rem] leading-tight text-muted">{p.name}</dt>
                <dd className="font-mono text-sm tabular-nums">{p.value}%</dd>
              </div>
            ))}
          </dl>
        </div>
      </div>

      <div className="flex flex-col gap-8 border-t border-ink p-6 sm:p-8">
        {noLiveSearch && (
          <p className="flex gap-3 border-l-2 border-signal bg-signal/5 px-4 py-3 text-sm">
            <TriangleAlert className="mt-0.5 h-4 w-4 shrink-0 text-signal" />
            <span>
              Live web search wasn&apos;t available, so these answers come from the AI&apos;s own knowledge and have no
              sources. The score is capped at 50. Treat this as a rough guide.
            </span>
          </p>
        )}

        <p className="font-display text-xl font-medium leading-snug tracking-tight sm:text-2xl">{judge.summary}</p>

        {judge.key_evidence.length > 0 && (
          <div className="flex flex-col gap-3">
            <span className="eyebrow">Key evidence</span>
            <ol className="flex flex-col">
              {judge.key_evidence.map((item, i) => (
                <li key={i} className="grid grid-cols-[2.5rem_1fr] border-t border-line py-3 text-[0.95rem]">
                  <span className="font-mono text-xs text-signal">{String(i + 1).padStart(2, "0")}</span>
                  <span>{item}</span>
                </li>
              ))}
            </ol>
          </div>
        )}

        {judge.insights.length > 0 && (
          <div className="grid gap-px border border-line bg-line sm:grid-cols-2">
            {judge.insights.map((insight, i) => (
              <div key={i} className="flex flex-col gap-2 bg-paper p-5">
                <span className="font-mono text-[0.7rem] uppercase tracking-[0.12em] text-signal">
                  {insight.title}
                </span>
                <p className="whitespace-pre-line text-sm leading-relaxed">{insight.text}</p>
              </div>
            ))}
          </div>
        )}

        {judge.caveats.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className="eyebrow">Caveats</span>
            <ul className="flex flex-col gap-1 text-sm text-muted">
              {judge.caveats.map((item, i) => (
                <li key={i}>— {item}</li>
              ))}
            </ul>
          </div>
        )}

        {(result.errors.length > 0 || disclaimer) && (
          <div className="flex flex-col gap-2 border-t border-line pt-4">
            {result.errors.length > 0 && (
              <details className="text-xs text-muted">
                <summary className="cursor-pointer font-mono uppercase tracking-wider">
                  {result.errors.length} warning{result.errors.length > 1 ? "s" : ""}
                </summary>
                <ul className="mt-2 flex flex-col gap-1">
                  {result.errors.map((e, i) => (
                    <li key={i}>— {e}</li>
                  ))}
                </ul>
              </details>
            )}
            {disclaimer && <p className="text-xs italic text-muted">{disclaimer}</p>}
          </div>
        )}
      </div>
    </section>
  );
}
