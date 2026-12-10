// components/AgentProgress.tsx - the live "who is working now" panel.
// It gets plain props from the verify page and just draws them, so it has no state of its own.

import type { Finding } from "@/lib/types";

export type StepStatus = "waiting" | "running" | "done" | "error";

interface Props {
  plannerStatus: StepStatus;
  subQuestions: string[];
  findings: Finding[];
  judgeStatus: StepStatus;
}

function StatusIcon({ status }: { status: StepStatus }) {
  if (status === "done") return <span className="text-green-600">✓</span>;
  if (status === "error") return <span className="text-red-600">✕</span>;
  if (status === "running")
    return (
      <span
        className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-indigo-200 border-t-indigo-600"
        aria-label="running"
      />
    );
  return <span className="inline-block h-4 w-4 rounded-full border-2 border-slate-300" aria-label="waiting" />;
}

function Step({ label, status, detail }: { label: string; status: StepStatus; detail?: string }) {
  const colour = status === "waiting" ? "text-slate-400" : "text-slate-900";
  return (
    <li className="flex items-start gap-3">
      <span className="mt-0.5 flex w-5 justify-center">
        <StatusIcon status={status} />
      </span>
      <div className={colour}>
        <p className="font-medium">{label}</p>
        {detail && <p className="text-sm text-slate-600">{detail}</p>}
      </div>
    </li>
  );
}

export default function AgentProgress({ plannerStatus, subQuestions, findings, judgeStatus }: Props) {
  return (
    <ol className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <Step label="Planner: splitting the claim into 3 questions" status={plannerStatus} />
      {[0, 1, 2].map((i) => {
        const finding = findings.find((f) => f.index === i);
        let status: StepStatus = "waiting";
        if (finding) status = finding.stance === "error" ? "error" : "done";
        else if (plannerStatus === "done") status = "running";
        return (
          <Step
            key={i}
            label={`Researcher ${i + 1}${finding ? `: ${finding.stance}` : ""}`}
            status={status}
            detail={subQuestions[i]}
          />
        );
      })}
      <Step label="Judge: weighing the evidence" status={judgeStatus} />
    </ol>
  );
}
