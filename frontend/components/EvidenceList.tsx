// components/EvidenceList.tsx - one expandable row per researcher finding.
// <details>/<summary> is a built-in HTML expand/collapse, so no JavaScript state is needed.

import { ArrowUpRight, ChevronDown } from "lucide-react";
import type { Finding, Stance } from "@/lib/types";

const STANCE_STYLE: Record<Stance, string> = {
  supports: "border-true text-true",
  refutes: "border-false text-false",
  mixed: "border-mixed text-mixed",
  insufficient: "border-line text-muted",
  error: "border-signal bg-signal text-white",
};

export default function EvidenceList({ findings }: { findings: Finding[] }) {
  if (findings.length === 0) return null;
  const sorted = [...findings].sort((a, b) => a.index - b.index);

  return (
    <section className="flex flex-col gap-4">
      <div className="flex items-baseline justify-between">
        <h2 className="font-display font-semibold tracking-tight text-3xl">The research</h2>
        <span className="eyebrow">{sorted.length} of 3 findings</span>
      </div>

      <div className="border-t border-ink">
        {sorted.map((f) => (
          <details key={f.index} className="rise group border-b border-line">
            <summary className="grid cursor-pointer list-none grid-cols-[2.5rem_1fr_auto] gap-3 py-5 [&::-webkit-details-marker]:hidden">
              <span className="pt-0.5 font-mono text-xs text-muted">Q{f.index + 1}</span>
              <div className="flex flex-col gap-2">
                <p className="font-medium leading-snug">{f.question}</p>
                <p className="text-sm text-muted">{f.summary}</p>
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span
                    className={`border px-2 py-0.5 font-mono text-[0.65rem] uppercase tracking-wider ${STANCE_STYLE[f.stance]}`}
                  >
                    {f.stance}
                  </span>
                  {f.stance !== "error" && (
                    <span className="font-mono text-[0.7rem] text-muted">{f.confidence}% confident</span>
                  )}
                  {f.stance !== "error" && !f.grounded && (
                    <span className="font-mono text-[0.7rem] text-muted">· no live search</span>
                  )}
                  {f.sources.length > 0 && (
                    <span className="font-mono text-[0.7rem] text-muted">· {f.sources.length} sources</span>
                  )}
                </div>
              </div>
              <ChevronDown className="mt-0.5 h-4 w-4 text-muted transition group-open:rotate-180" />
            </summary>

            <div className="flex flex-col gap-5 pb-6 pl-[3.25rem] text-sm">
              {f.answer && <p className="whitespace-pre-line leading-relaxed text-ink/85">{f.answer}</p>}

              {f.sources.length > 0 && (
                <div className="flex flex-col gap-2">
                  <span className="eyebrow">Sources</span>
                  <ul className="flex flex-wrap gap-2">
                    {f.sources.map((s, i) => (
                      <li key={i}>
                        <a
                          href={s.uri}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 border border-line bg-card px-2.5 py-1 font-mono text-xs transition hover:border-ink"
                        >
                          {s.title}
                          <ArrowUpRight className="h-3 w-3" />
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {f.search_queries.length > 0 && (
                <div className="flex flex-col gap-2">
                  <span className="eyebrow">Searched for</span>
                  <ul className="flex flex-wrap gap-2">
                    {f.search_queries.map((q, i) => (
                      <li key={i} className="bg-line/60 px-2 py-0.5 font-mono text-xs text-muted">
                        {q}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </details>
        ))}
      </div>
    </section>
  );
}
