// components/AgentProgress.tsx - the live pipeline: who is working right now.
// It gets plain props from the verify page and just draws them, so it has no state of its own.

import { Check, LoaderCircle, X } from "lucide-react";
import type { Finding } from "@/lib/types";

export type StepStatus = "waiting" | "running" | "done" | "error";

interface Props {
  plannerStatus: StepStatus;
  subQuestions: string[];
  findings: Finding[];
  judgeStatus: StepStatus;
  elapsed: number;
}

function Dot({ status }: { status: StepStatus }) {
  const base = "relative z-[1] flex h-6 w-6 items-center justify-center rounded-full border";
  if (status === "done")
    return (
      <span className={`${base} border-ink bg-ink text-paper`}>
        <Check className="h-3.5 w-3.5" strokeWidth={2.5} />
      </span>
    );
  if (status === "error")
    return (
      <span className={`${base} border-signal bg-signal text-white`}>
        <X className="h-3.5 w-3.5" strokeWidth={2.5} />
      </span>
    );
  if (status === "running")
    return (
      <span className={`${base} border-signal bg-card text-signal`}>
        <LoaderCircle className="h-3.5 w-3.5 animate-spin" strokeWidth={2.5} />
      </span>
    );
  return <span className={`${base} border-line bg-card`} />;
}

function Step({ tag, label, status, detail }: { tag: string; label: string; status: StepStatus; detail?: string }) {
  return (
    <li className="relative grid grid-cols-[1.5rem_1fr] gap-4 pb-6 last:pb-0">
      <Dot status={status} />
      <div className={status === "waiting" ? "opacity-45" : ""}>
        <div className="flex items-baseline gap-3">
          <span className="font-mono text-[0.7rem] uppercase tracking-wider text-muted">{tag}</span>
          <span className="font-medium">{label}</span>
        </div>
        {detail && <p className="rise mt-1 text-sm text-muted">{detail}</p>}
      </div>
    </li>
  );
}

export default function AgentProgress({ plannerStatus, subQuestions, findings, judgeStatus, elapsed }: Props) {
  return (
    <section className="border border-line bg-card p-6">
      <div className="mb-6 flex items-baseline justify-between">
        <span className="eyebrow">Live pipeline</span>
        <span className="font-mono text-xs tabular-nums text-muted">{elapsed.toFixed(1)}s</span>
      </div>
      <ol className="relative">
        {/* the thin vertical line behind the dots */}
        <span className="absolute bottom-3 left-[11px] top-3 w-px bg-line" aria-hidden />
        <Step tag="Plan" label="Splitting the claim into 3 questions" status={plannerStatus} />
        {[0, 1, 2].map((i) => {
          const finding = findings.find((f) => f.index === i);
          let status: StepStatus = "waiting";
          if (finding) status = finding.stance === "error" ? "error" : "done";
          else if (plannerStatus === "done") status = "running";
          return (
            <Step
              key={i}
              tag={`Res ${i + 1}`}
              label={finding ? `Done: ${finding.stance}` : status === "running" ? "Investigating…" : "Researcher"}
              status={status}
              detail={subQuestions[i]}
            />
          );
        })}
        <Step tag="Judge" label="Weighing the evidence" status={judgeStatus} />
      </ol>
    </section>
  );
}
