// components/EvidenceList.tsx - one expandable card per researcher finding.
// <details>/<summary> is a built-in HTML expand/collapse, so no JavaScript state is needed.

import type { Finding, Stance } from "@/lib/types";

const STANCE_STYLES: Record<Stance, string> = {
  supports: "bg-green-100 text-green-800",
  refutes: "bg-red-100 text-red-800",
  mixed: "bg-amber-100 text-amber-800",
  insufficient: "bg-slate-100 text-slate-700",
  error: "bg-red-50 text-red-600",
};

export default function EvidenceList({ findings }: { findings: Finding[] }) {
  if (findings.length === 0) return null;
  const sorted = [...findings].sort((a, b) => a.index - b.index);

  return (
    <section className="flex flex-col gap-3">
      <h2 className="text-lg font-semibold">What each researcher found</h2>
      {sorted.map((f) => (
        <details key={f.index} className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <summary className="flex cursor-pointer list-none flex-col gap-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-semibold uppercase text-slate-500">Question {f.index + 1}</span>
              <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${STANCE_STYLES[f.stance]}`}>
                {f.stance}
              </span>
              {f.stance !== "error" && <span className="text-xs text-slate-500">{f.confidence}% confident</span>}
              {f.stance !== "error" && !f.grounded && (
                <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs text-slate-600">no live search</span>
              )}
              <span className="ml-auto text-xs text-indigo-600 group-open:hidden">Show details ▾</span>
              <span className="ml-auto hidden text-xs text-indigo-600 group-open:inline">Hide ▴</span>
            </div>
            <p className="font-medium">{f.question}</p>
            <p className="text-sm text-slate-600">{f.summary}</p>
          </summary>

          <div className="mt-4 flex flex-col gap-4 border-t border-slate-100 pt-4 text-sm">
            {f.answer && <p className="whitespace-pre-line text-slate-700">{f.answer}</p>}

            {f.sources.length > 0 && (
              <div>
                <h4 className="mb-1 font-semibold">Sources</h4>
                <ul className="flex flex-wrap gap-2">
                  {f.sources.map((s, i) => (
                    <li key={i}>
                      <a
                        href={s.uri}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-block rounded-lg border border-slate-200 px-2.5 py-1 text-indigo-700 hover:bg-indigo-50"
                      >
                        {s.title} ↗
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {f.search_queries.length > 0 && (
              <div>
                <h4 className="mb-1 font-semibold">What it searched</h4>
                <ul className="flex flex-wrap gap-2 text-xs text-slate-600">
                  {f.search_queries.map((q, i) => (
                    <li key={i} className="rounded-md bg-slate-100 px-2 py-1 font-mono">
                      {q}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </details>
      ))}
    </section>
  );
}
