"use client";
// components/ClaimForm.tsx - the text box, example chips and Verify button.
// "use client" = this component runs in the browser, because it reacts to typing.

import { ArrowRight, CornerDownLeft } from "lucide-react";
import { useState } from "react";
import { CLAIM_MAX_CHARS, CLAIM_MIN_CHARS } from "@/lib/types";

interface Props {
  placeholder: string;
  examples: string[];
  disabled: boolean;
  onSubmit: (claim: string) => void;
}

export default function ClaimForm({ placeholder, examples, disabled, onSubmit }: Props) {
  const [claim, setClaim] = useState("");
  const length = claim.trim().length;
  const tooShort = length < CLAIM_MIN_CHARS;
  const tooLong = length > CLAIM_MAX_CHARS;
  const canSubmit = !disabled && !tooShort && !tooLong;

  function submit() {
    if (canSubmit) onSubmit(claim.trim());
  }

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault(); // stop the browser from reloading the page
    submit();
  }

  // Ctrl+Enter (or Cmd+Enter on Mac) submits, like many chat apps.
  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      submit();
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <div className="border border-ink bg-card transition focus-within:shadow-[4px_4px_0_0_var(--color-ink)]">
        <textarea
          value={claim}
          onChange={(e) => setClaim(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          rows={4}
          disabled={disabled}
          aria-label="Claim to check"
          className="block w-full resize-y bg-transparent p-5 text-lg outline-none placeholder:text-muted/70 disabled:opacity-60"
        />
        <div className="flex items-center justify-between gap-4 border-t border-line px-5 py-3">
          <span className={`font-mono text-xs ${tooLong ? "text-signal" : "text-muted"}`}>
            {length}/{CLAIM_MAX_CHARS}
            <span className="ml-3 hidden items-center gap-1 sm:inline-flex">
              <CornerDownLeft className="h-3 w-3" /> Ctrl + Enter
            </span>
          </span>
          <button
            type="submit"
            disabled={!canSubmit}
            className="group inline-flex items-center gap-2 bg-ink px-5 py-2.5 text-sm font-medium text-paper transition hover:bg-signal disabled:cursor-not-allowed disabled:bg-line disabled:text-muted"
          >
            {disabled ? "Checking…" : "Verify claim"}
            {!disabled && <ArrowRight className="h-4 w-4 transition group-hover:translate-x-0.5" />}
          </button>
        </div>
      </div>

      {examples.length > 0 && !disabled && (
        <div className="flex flex-wrap items-center gap-2">
          <span className="eyebrow mr-1">Try</span>
          {examples.map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => setClaim(example)}
              className="max-w-full truncate border border-line px-3 py-1 text-left text-xs text-muted transition hover:border-ink hover:text-ink sm:max-w-sm"
            >
              {example}
            </button>
          ))}
        </div>
      )}
    </form>
  );
}
