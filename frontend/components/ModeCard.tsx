// components/ModeCard.tsx - one clickable cell in the home page's mode grid.
// <Link> from next/link moves to another page without a full page reload.

import { ArrowUpRight } from "lucide-react";
import Link from "next/link";
import { MODE_META, modeIndex } from "@/lib/modeMeta";
import type { Mode } from "@/lib/types";

export default function ModeCard({ mode }: { mode: Mode }) {
  const Icon = MODE_META[mode.id]?.icon;

  return (
    <Link
      href={`/verify/${mode.id}`}
      className="group relative flex min-h-56 flex-col justify-between gap-8 bg-card p-6 transition-colors duration-200 hover:bg-ink hover:text-paper"
    >
      <div className="flex items-start justify-between">
        <span className="font-mono text-xs text-muted group-hover:text-paper/60">{modeIndex(mode.id)}</span>
        {Icon ? (
          <Icon className="h-6 w-6 text-ink/70 transition group-hover:text-signal" strokeWidth={1.5} />
        ) : (
          <span aria-hidden>{mode.icon}</span>
        )}
      </div>
      <div className="flex flex-col gap-2">
        <h2 className="font-display font-semibold tracking-tight text-3xl leading-none">{mode.name}</h2>
        <p className="text-sm text-muted group-hover:text-paper/70">{mode.tagline}</p>
      </div>
      <ArrowUpRight
        className="absolute bottom-6 right-6 h-5 w-5 -translate-x-1 translate-y-1 opacity-0 transition group-hover:translate-x-0 group-hover:translate-y-0 group-hover:opacity-100"
        strokeWidth={1.5}
      />
    </Link>
  );
}
