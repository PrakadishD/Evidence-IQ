// lib/types.ts - TypeScript versions of backend/schemas.py.
// If you change a Pydantic model in the backend, change the matching type here.

export type Verdict = "TRUE" | "MOSTLY_TRUE" | "MIXED" | "MOSTLY_FALSE" | "FALSE" | "UNVERIFIABLE";
export type Stance = "supports" | "refutes" | "mixed" | "insufficient" | "error";

/** One mode as returned by GET /api/modes */
export interface Mode {
  id: string;
  name: string;
  tagline: string;
  icon: string;
  input_hint: string;
  disclaimer: string | null;
}

export interface VerifyRequest {
  claim: string;
  mode: string;
}

export interface Source {
  title: string;
  uri: string;
}

export interface Finding {
  index: number;
  question: string;
  answer: string;
  stance: Stance;
  confidence: number;
  summary: string;
  sources: Source[];
  search_queries: string[];
  grounded: boolean; // false = answered without Google Search, so no sources
}

export interface Insight {
  title: string;
  text: string;
}

export interface JudgeOutput {
  verdict: Verdict;
  confidence: number;
  summary: string;
  key_evidence: string[];
  caveats: string[];
  insights: Insight[];
}

export interface StrengthScore {
  score: number;
  label: "Weak" | "Moderate" | "Strong";
  judge_confidence: number;
  agreement: number;
  source_coverage: number;
}

export interface VerifyResult {
  claim: string;
  mode: string;
  sub_questions: string[];
  findings: Finding[];
  judge: JudgeOutput;
  strength: StrengthScore;
  all_sources: Source[];
  errors: string[];
  elapsed_seconds: number;
}

/** Events sent by POST /api/verify/stream (Server-Sent Events). */
export type StreamEvent =
  | { event: "planner"; data: { sub_questions: string[] } }
  | { event: "finding"; data: Finding }
  | { event: "result"; data: VerifyResult }
  | { event: "error"; data: { message: string } };

/** Character limits, same as backend/config.py */
export const CLAIM_MIN_CHARS = 10;
export const CLAIM_MAX_CHARS = 2000;
