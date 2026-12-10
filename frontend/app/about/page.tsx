// app/about/page.tsx - a static page explaining how EvidenceIQ works (/about).
// It has no data fetching, so Next.js builds it into plain HTML at build time.

import type { Metadata } from "next";

export const metadata: Metadata = { title: "How it works - EvidenceIQ" };

const STEPS = [
  {
    icon: "🧭",
    title: "1. Planner",
    text: "Gemini splits your claim into 3 smaller, searchable questions. Each mode tells it what to focus on, for example clinical evidence in Medical Myths or registrations in Due Diligence.",
  },
  {
    icon: "🔍",
    title: "2. Three researchers, in parallel",
    text: "Each question goes to its own researcher agent. They run at the same time and use Gemini with Google Search grounding, so answers come from the live web. Source links are taken from Google's grounding metadata, never typed by the model.",
  },
  {
    icon: "⚖️",
    title: "3. Judge",
    text: "The judge reads all three findings and returns a verdict (True, Mostly true, Mixed, Mostly false, False or Unverifiable), the key evidence, caveats and mode-specific extras like a suggested reply.",
  },
  {
    icon: "📊",
    title: "4. Evidence strength score",
    text: "Plain math, not AI: 50% judge confidence + 30% how many researchers agree with the verdict + 20% how many different websites were used. It says how solid the evidence is, not whether the claim is true.",
  },
];

const STACK = [
  ["Frontend", "Next.js (App Router), React, TypeScript, Tailwind CSS"],
  ["Backend", "Python, FastAPI, Server-Sent Events for live progress"],
  ["Agents", "LangGraph: planner → 3 parallel researchers (Send API) → judge"],
  ["AI", "Google Gemini via the google-genai SDK, with Google Search grounding"],
  ["Reliability", "Retry with exponential backoff, tolerant JSON parsing, fallbacks so a bad reply never crashes the app"],
];

export default function AboutPage() {
  return (
    <div className="flex flex-col gap-10">
      <section className="flex flex-col gap-3">
        <h1 className="text-3xl font-bold">How EvidenceIQ works</h1>
        <p className="max-w-3xl text-slate-600">
          EvidenceIQ is a multi-agent fact-checker. Instead of asking one AI for an answer, it splits the work between
          specialised agents, makes them search the web, and shows you every source so you can check it yourself.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2">
        {STEPS.map((step) => (
          <div key={step.title} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-2 text-3xl" aria-hidden>
              {step.icon}
            </div>
            <h2 className="mb-2 text-lg font-semibold">{step.title}</h2>
            <p className="text-sm text-slate-600">{step.text}</p>
          </div>
        ))}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-semibold">Tech stack</h2>
        <dl className="grid gap-3 sm:grid-cols-[10rem_1fr]">
          {STACK.map(([name, value]) => (
            <div key={name} className="contents">
              <dt className="font-medium">{name}</dt>
              <dd className="text-sm text-slate-600">{value}</dd>
            </div>
          ))}
        </dl>
      </section>

      <p className="text-xs text-slate-500">
        EvidenceIQ can be wrong. It is a research helper, not medical, legal or financial advice.
      </p>
    </div>
  );
}
