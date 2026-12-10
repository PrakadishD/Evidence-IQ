// app/page.tsx - the home page ("/").
//
// This is a SERVER Component (no "use client" at the top): it runs on the server,
// fetches the modes from the backend, and sends finished HTML to the browser.
// The fetch happens on every request, so it sits inside <Suspense>: Next.js sends
// the page shell instantly and streams the mode cards in when they are ready.

import { Suspense } from "react";
import ModeCard from "@/components/ModeCard";
import { API_URL, getModes } from "@/lib/api";

async function ModeGrid() {
  // Fetch first, then build the JSX outside any try/catch (React's recommended pattern).
  const modes = await getModes().catch(() => null);

  if (!modes) {
    return (
      <div className="border border-dashed border-signal/60 bg-card p-6 text-sm">
        <p className="font-medium">Can&apos;t reach the backend at {API_URL}.</p>
        <p className="mt-1 text-muted">
          Start it in another terminal:{" "}
          <code className="font-mono text-ink">cd backend &amp;&amp; uvicorn api:app --reload --port 8000</code>
        </p>
      </div>
    );
  }

  return (
    // gap-px on a coloured background draws thin 1px lines between the cells
    <div className="grid gap-px border border-line bg-line sm:grid-cols-2 lg:grid-cols-3">
      {modes.map((mode) => (
        <ModeCard key={mode.id} mode={mode} />
      ))}
    </div>
  );
}

function ModeGridSkeleton() {
  return (
    <div className="grid gap-px border border-line bg-line sm:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: 6 }).map((_, i) => (
        <div key={i} className="min-h-56 animate-pulse bg-card" />
      ))}
    </div>
  );
}

const PIPELINE = [
  ["01", "Plan", "The claim is split into 3 searchable questions"],
  ["02", "Research ×3", "Three agents investigate them in parallel"],
  ["03", "Judge", "A verdict, the key evidence and a strength score"],
];

export default function HomePage() {
  return (
    <div className="flex flex-col gap-16">
      <section className="grid gap-10 lg:grid-cols-[1.4fr_1fr] lg:items-end">
        <div className="flex flex-col gap-6">
          <span className="eyebrow">Multi-agent fact verification</span>
          <h1 className="font-display font-semibold text-5xl leading-[0.95] tracking-tighter sm:text-6xl lg:text-7xl">
            Check it <span className="text-signal">before</span> you share it.
          </h1>
          <p className="max-w-xl text-lg text-muted">
            Paste a forward, a headline or a health tip. EvidenceIQ breaks it down, researches each part and tells you
            how solid the evidence really is.
          </p>
        </div>

        <ol className="flex flex-col border-t border-ink">
          {PIPELINE.map(([n, title, text]) => (
            <li key={n} className="grid grid-cols-[3rem_1fr] gap-2 border-b border-line py-4">
              <span className="font-mono text-xs text-signal">{n}</span>
              <div>
                <p className="font-medium">{title}</p>
                <p className="text-sm text-muted">{text}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <section className="flex flex-col gap-5">
        <div className="flex items-baseline justify-between">
          <h2 className="font-display font-semibold tracking-tight text-3xl">Choose a mode</h2>
          <span className="eyebrow">6 modes</span>
        </div>
        <Suspense fallback={<ModeGridSkeleton />}>
          <ModeGrid />
        </Suspense>
      </section>
    </div>
  );
}
