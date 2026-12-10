// app/about/page.tsx - a static page explaining how EvidenceIQ works (/about).
// It has no data fetching, so Next.js builds it into plain HTML at build time.

import type { Metadata } from "next";

export const metadata: Metadata = { title: "How it works - EvidenceIQ" };

const STEPS = [
  {
    title: "Planner",
    text: "Gemini splits your claim into 3 smaller, searchable questions. Each mode tells it what to focus on, for example clinical evidence in Medical Myths or registrations in Due Diligence.",
  },
  {
    title: "Three researchers, in parallel",
    text: "Each question goes to its own researcher agent, and all three run at the same time. With Google Search grounding they read the live web, and source links come from Google's grounding metadata, never typed by the model. Without search quota they answer from the model's own knowledge and are clearly marked.",
  },
  {
    title: "Judge",
    text: "The judge reads all three findings and returns a verdict (True, Mostly true, Mixed, Mostly false, False or Unverifiable), the key evidence, caveats and mode-specific extras like a suggested reply.",
  },
  {
    title: "Evidence strength score",
    text: "Plain math, not AI: 50% judge confidence + 30% how many researchers agree with the verdict + 20% how many different websites were used, capped at 50 without live search. It measures how solid the evidence is, not whether the claim is true.",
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
    <div className="flex flex-col gap-16">
      <section className="flex max-w-3xl flex-col gap-5">
        <span className="eyebrow">How it works</span>
        <h1 className="font-display font-semibold tracking-tight text-6xl leading-[0.95] sm:text-7xl">
          One question is easy to fake. <span className="text-signal">Three</span> are harder.
        </h1>
        <p className="text-lg text-muted">
          Instead of asking one AI for an answer, EvidenceIQ splits the work between specialised agents and shows every
          step, so you can check the reasoning yourself.
        </p>
      </section>

      <section className="border-t border-ink">
        {STEPS.map((step, i) => (
          <div key={step.title} className="grid gap-3 border-b border-line py-8 md:grid-cols-[6rem_16rem_1fr]">
            <span className="font-display font-semibold tracking-tight text-5xl leading-none text-signal">{String(i + 1).padStart(2, "0")}</span>
            <h2 className="font-display font-semibold tracking-tight text-3xl leading-tight">{step.title}</h2>
            <p className="max-w-2xl text-muted">{step.text}</p>
          </div>
        ))}
      </section>

      <section className="flex flex-col gap-5">
        <h2 className="font-display font-semibold tracking-tight text-3xl">Built with</h2>
        <dl className="grid gap-px border border-line bg-line sm:grid-cols-2 lg:grid-cols-3">
          {STACK.map(([name, value]) => (
            <div key={name} className="flex flex-col gap-2 bg-card p-5">
              <dt className="eyebrow">{name}</dt>
              <dd className="text-sm">{value}</dd>
            </div>
          ))}
        </dl>
      </section>

      <p className="eyebrow">EvidenceIQ can be wrong. It is a research helper, not medical, legal or financial advice.</p>
    </div>
  );
}
