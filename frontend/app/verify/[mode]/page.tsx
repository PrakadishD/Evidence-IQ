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

import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import AgentProgress, { type StepStatus } from "@/components/AgentProgress";
import ClaimForm from "@/components/ClaimForm";
import EvidenceList from "@/components/EvidenceList";
import VerdictCard from "@/components/VerdictCard";
import { getModes, verifyStream } from "@/lib/api";
import { MODE_META, modeIndex } from "@/lib/modeMeta";
import type { Finding, Mode, VerifyResult } from "@/lib/types";

function VerifyScreen() {
  const { mode: modeId } = useParams<{ mode: string }>();

  // --- state: everything on screen that can change ---
  const [mode, setMode] = useState<Mode | null>(null);
  const [modeError, setModeError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [claim, setClaim] = useState("");
  const [plannerStatus, setPlannerStatus] = useState<StepStatus>("waiting");
  const [judgeStatus, setJudgeStatus] = useState<StepStatus>("waiting");
  const [subQuestions, setSubQuestions] = useState<string[]>([]);
  const [findings, setFindings] = useState<Finding[]>([]);
  const [result, setResult] = useState<VerifyResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [elapsed, setElapsed] = useState(0);
  const abortRef = useRef<AbortController | null>(null);

  // Load this mode's name and hint once when the page opens.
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

  // A small stopwatch while a check is running.
  useEffect(() => {
    if (!running) return;
    const start = performance.now();
    const timer = setInterval(() => setElapsed((performance.now() - start) / 1000), 100);
    return () => clearInterval(timer);
  }, [running]);

  async function handleVerify(text: string) {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    // reset the screen for a new check
    setClaim(text);
    setRunning(true);
    setElapsed(0);
    setError(null);
    setResult(null);
    setFindings([]);
    setSubQuestions([]);
    setPlannerStatus("running");
    setJudgeStatus("waiting");

    let received = 0;
    try {
      await verifyStream(
        { claim: text, mode: modeId },
        (ev) => {
          if (ev.event === "planner") {
            setSubQuestions(ev.data.sub_questions);
            setPlannerStatus("done");
          } else if (ev.event === "finding") {
            received += 1;
            setFindings((prev) => [...prev.filter((f) => f.index !== ev.data.index), ev.data]);
            if (received === 3) setJudgeStatus("running");
          } else if (ev.event === "result") {
            setResult(ev.data);
            setFindings(ev.data.findings);
            setJudgeStatus("done");
          } else if (ev.event === "error") {
            setError(ev.data.message);
            setJudgeStatus("error");
          }
        },
        controller.signal,
      );
    } catch (e) {
      if (!controller.signal.aborted) {
        setError(e instanceof Error ? e.message : "Something went wrong.");
        setJudgeStatus("error");
      }
    } finally {
      if (!controller.signal.aborted) setRunning(false);
    }
  }

  if (modeError) {
    return (
      <div className="flex flex-col gap-4">
        <p className="border-l-2 border-signal bg-card p-5">{modeError}</p>
        <Link href="/" className="inline-flex items-center gap-2 text-sm text-muted hover:text-ink">
          <ArrowLeft className="h-4 w-4" /> All modes
        </Link>
      </div>
    );
  }

  const meta = MODE_META[modeId];
  const Icon = meta?.icon;
  const started = plannerStatus !== "waiting";

  return (
    <div className="flex flex-col gap-12">
      <header className="flex flex-col gap-4">
        <Link href="/" className="inline-flex w-fit items-center gap-2 font-mono text-xs uppercase tracking-wider text-muted hover:text-ink">
          <ArrowLeft className="h-3.5 w-3.5" /> All modes
        </Link>
        <div className="flex items-end justify-between gap-6 border-b border-ink pb-6">
          <div className="flex flex-col gap-3">
            <span className="eyebrow">Mode {modeIndex(modeId)}</span>
            <h1 className="font-display font-semibold tracking-tight text-5xl leading-none sm:text-6xl">{mode?.name ?? "Loading…"}</h1>
            <p className="text-muted">{mode?.tagline ?? " "}</p>
          </div>
          {Icon && <Icon className="hidden h-12 w-12 shrink-0 text-signal sm:block" strokeWidth={1.25} />}
        </div>
      </header>

      <div className="grid gap-10 lg:grid-cols-[1fr_20rem]">
        <div className="flex min-w-0 flex-col gap-10">
          <ClaimForm
            placeholder={mode?.input_hint ?? "Paste a claim to check"}
            examples={meta?.examples ?? []}
            disabled={running || !mode}
            onSubmit={handleVerify}
          />

          {error && <p className="border-l-2 border-signal bg-card p-4 text-sm">{error}</p>}

          {started && claim && (
            <blockquote className="rise border-l-2 border-ink pl-5 font-display text-xl font-medium leading-snug tracking-tight text-ink/80">
              “{claim}”
            </blockquote>
          )}

          {result && <VerdictCard result={result} disclaimer={mode?.disclaimer} />}
          <EvidenceList findings={findings} />
        </div>

        <aside className="max-lg:order-first lg:sticky lg:top-20 lg:self-start">
          {started ? (
            <AgentProgress
              plannerStatus={plannerStatus}
              subQuestions={subQuestions}
              findings={findings}
              judgeStatus={judgeStatus}
              elapsed={result ? result.elapsed_seconds : elapsed}
            />
          ) : (
            <div className="hidden flex-col gap-3 border border-dashed border-line p-6 text-sm text-muted lg:flex">
              <span className="eyebrow">What happens next</span>
              <p>A planner writes 3 questions, three researchers answer them in parallel, and a judge gives the verdict.</p>
              <p>A check takes about 20–40 seconds.</p>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}

export default function VerifyPage() {
  return (
    <Suspense fallback={<p className="eyebrow">Loading…</p>}>
      <VerifyScreen />
    </Suspense>
  );
}
