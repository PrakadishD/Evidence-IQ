// components/ModeCard.tsx - one clickable card on the home page.
// <Link> from next/link moves to another page without a full page reload.

import Link from "next/link";
import type { Mode } from "@/lib/types";

export default function ModeCard({ mode }: { mode: Mode }) {
  return (
    <Link
      href={`/verify/${mode.id}`}
      className="group flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-0.5 hover:border-indigo-300 hover:shadow-md"
    >
      <span className="text-3xl" aria-hidden>
        {mode.icon}
      </span>
      <h2 className="text-lg font-semibold group-hover:text-indigo-600">{mode.name}</h2>
      <p className="text-sm text-slate-600">{mode.tagline}</p>
      <span className="mt-auto text-sm font-medium text-indigo-600">Start checking →</span>
    </Link>
  );
}
