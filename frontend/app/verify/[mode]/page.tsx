"use client";
// app/verify/[mode]/page.tsx - the checking page, e.g. /verify/medical_myths
//
// The folder name [mode] (with square brackets) is a DYNAMIC ROUTE: whatever is in
// that part of the URL becomes a variable we read with useParams().
// This is a CLIENT Component ("use client") because it keeps state (useState),
// reacts to clicks, and reads the live stream from the backend.
//
// The mode isn't known until someone visits the URL, so the part that reads it
// sits inside <Suspense> (Next.js shows the fallback while it resolves).

import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import AgentProgress, { type StepStatus } from "@/components/AgentProgress";
import ClaimForm from "@/components/ClaimForm";
import EvidenceList from "@/components/EvidenceList";
import VerdictCard from "@/components/VerdictCard";
import { getModes, verifyStream } from "@/lib/api";
import type { Finding, Mode, VerifyResult } from "@/lib/types";

function VerifyScreen() {
  const { mode: modeId } = useParams<{ mode: string }>();

  // --- state: everything on screen that can change ---
  const [mode, setMode] = useState<Mode | null>(null);
  const [modeError, setModeError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [plannerStatus, setPlannerStatus] = useState<StepStatus>("waiting");
  const [judgeStatus, setJudgeStatus] = useState<StepStatus>("waiting");
  const [subQuestions, setSubQuestions] = useState<string[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [result, setResult] = useState<VerifyResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  // Load this mode's name, icon and hint once when the page opens.
  useEffect(() => {
    getModes()
      .then((modes) => {
        const found = modes.find((m) => m.id === modeId);
        if (found) setMode(found);
        else setModeError(`There is no mode called "${modeId}".`);
      })
      .catch(() => setModeError("Can't reach the backend. Is it running on port 8000?"));
    return () => abortRef.current?.abort(); // stop any running check if we leave the page
  }, [modeId]);

  async function handleVerify(claim: string) {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    // reset the screen for a new check
    setRunning(true);
    setError(null);
    setResult(null);
    setFindings([]);
    setSubQuestions([]);
    setPlannerStatus("running");
    setJudgeStatus("waiting");

    try {
      await verifyStream(
        { claim, mode: modeId },
        (ev) => {
          if (ev.event === "planner") {
            setSubQuestions(ev.data.sub_questions);
            setPlannerStatus("done");
          } else if (ev.event === "finding") {
            setFindings((prev) => {
              const next = [...prev.filter((f) => f.index !== ev.data.index), ev.data];
              if (next.length === 3) setJudgeStatus("running");
              return next;
            });
          } else if (ev.event === "result") {
            setResult(ev.data);
            setFindings(ev.data.findings);
            setJudgeStatus("done");
          } else if (ev.event === "error") {
            setError(ev.data.message);
          }
        },
        controller.signal,
      );
    } catch (e) {
      if (!controller.signal.aborted) setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      if (!controller.signal.aborted) setRunning(false);
    }
  }

  if (modeError) {
    return (
      <div className="flex flex-col gap-4">
        <p className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-800">{modeError}</p>
        <Link href="/" className="text-indigo-600 hover:underline">
          ← Back to all modes
        </Link>
      </div>
    );
  }

  const started = plannerStatus !== "waiting";

  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-2">
        <Link href="/" className="text-sm text-indigo-600 hover:underline">
          ← All modes
        </Link>
        <h1 className="flex items-center gap-3 text-3xl font-bold">
          <span aria-hidden>{mode?.icon ?? "…"}</span>
          {mode?.name ?? "Loading…"}
        </h1>
        {mode && <p className="text-slate-600">{mode.tagline}</p>}
      </div>

      <ClaimForm
        placeholder={mode?.input_hint ?? "Paste a claim to check"}
        disabled={running || !mode}
        onSubmit={handleVerify}
      />

      {error && <p className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">{error}</p>}

      {started && !result && (
        <AgentProgress
          plannerStatus={plannerStatus}
          subQuestions={subQuestions}
          findings={findings}
          judgeStatus={error ? "error" : judgeStatus}
        />
      )}

      {result && <VerdictCard result={result} disclaimer={mode?.disclaimer} />}
      <EvidenceList findings={findings} />
    </div>
  );
}

export default function VerifyPage() {
  return (
    <Suspense fallback={<p className="text-slate-500">Loading…</p>}>
      <VerifyScreen />
    </Suspense>
  );
}
