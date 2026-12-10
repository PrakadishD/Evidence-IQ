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
  // Fetch first, then build the JSX outside the try/catch (React's recommended pattern).
  const modes = await getModes().catch(() => null);

  if (!modes) {
    return (
      <div className="rounded-2xl border border-amber-300 bg-amber-50 p-6 text-sm text-amber-900">
        <p className="font-semibold">Can&apos;t reach the backend at {API_URL}.</p>
        <p className="mt-1">
          Start it in another terminal: <code className="font-mono">cd backend &amp;&amp; uvicorn api:app --reload --port 8000</code>
        </p>
      </div>
    );
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {modes.map((mode) => (
        <ModeCard key={mode.id} mode={mode} />
      ))}
    </div>
  );
}

function ModeGridSkeleton() {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: 6 }).map((_, i) => (
        <div key={i} className="h-44 animate-pulse rounded-2xl bg-slate-200" />
      ))}
    </div>
  );
}

export default function HomePage() {
  return (
    <div className="flex flex-col gap-10">
      <section className="flex flex-col gap-4 text-center">
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          Don&apos;t share it until you&apos;ve <span className="text-indigo-600">checked it</span>.
        </h1>
        <p className="mx-auto max-w-2xl text-slate-600">
          A planner splits your claim into 3 questions, three AI researchers search the live web in parallel, and a
          judge gives a verdict with sources and an evidence strength score.
        </p>
      </section>

      <section>
        <h2 className="mb-4 text-sm font-semibold uppercase tracking-wide text-slate-500">Pick a mode</h2>
        <Suspense fallback={<ModeGridSkeleton />}>
          <ModeGrid />
        </Suspense>
      </section>
    </div>
  );
}
