"use client";
// components/ClaimForm.tsx - the text box + Verify button.
// "use client" = this component runs in the browser, because it reacts to typing.

import { useState } from "react";
import { CLAIM_MAX_CHARS, CLAIM_MIN_CHARS } from "@/lib/types";

interface Props {
  placeholder: string;
  disabled: boolean;
  onSubmit: (claim: string) => void;
}

export default function ClaimForm({ placeholder, disabled, onSubmit }: Props) {
  const [claim, setClaim] = useState("");
  const length = claim.trim().length;
  const tooShort = length < CLAIM_MIN_CHARS;
  const tooLong = length > CLAIM_MAX_CHARS;

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault(); // stop the browser from reloading the page
    if (!tooShort && !tooLong && !disabled) onSubmit(claim.trim());
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <textarea
        value={claim}
        onChange={(e) => setClaim(e.target.value)}
        placeholder={placeholder}
        rows={5}
        disabled={disabled}
        className="w-full resize-y rounded-2xl border border-slate-300 bg-white p-4 text-base shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 disabled:bg-slate-100"
      />
      <div className="flex items-center justify-between gap-4">
        <span className={`text-xs ${tooLong ? "text-red-600" : "text-slate-500"}`}>
          {length} / {CLAIM_MAX_CHARS} characters
          {tooShort && length > 0 ? ` (at least ${CLAIM_MIN_CHARS})` : ""}
        </span>
        <button
          type="submit"
          disabled={disabled || tooShort || tooLong}
          className="rounded-xl bg-indigo-600 px-6 py-2.5 font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
        >
          {disabled ? "Checking…" : "Verify"}
        </button>
      </div>
    </form>
  );
}
