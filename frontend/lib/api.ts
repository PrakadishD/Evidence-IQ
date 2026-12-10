// lib/api.ts - every call from the website to the FastAPI backend lives here.
// Pages and components import these functions instead of calling fetch() directly,
// so the backend URL and error handling are in one place.

import type { Mode, StreamEvent, VerifyRequest, VerifyResult } from "@/lib/types";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

/** Read the backend's {"detail": "..."} error message, or fall back to the HTTP status. */
async function errorMessage(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body?.detail === "string") return body.detail;
  } catch {
    // body was not JSON - ignore
  }
  return `Request failed (HTTP ${res.status})`;
}

/** GET /api/modes - the 6 modes. Works in Server and Client Components. */
export async function getModes(): Promise<Mode[]> {
  const res = await fetch(`${API_URL}/api/modes`);
  if (!res.ok) throw new Error(await errorMessage(res));
  return res.json();
}

/** POST /api/verify - waits for the whole check and returns the final result. */
export async function verify(req: VerifyRequest): Promise<VerifyResult> {
  const res = await fetch(`${API_URL}/api/verify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!res.ok) throw new Error(await errorMessage(res));
  return res.json();
}

/** Turn one SSE block ("event: x\ndata: {...}") into a StreamEvent, or null if it's malformed. */
function parseSseBlock(block: string): StreamEvent | null {
  let event = "message";
  const dataLines: string[] = [];
  for (const line of block.split("\n")) {
    if (line.startsWith("event:")) event = line.slice(6).trim();
    else if (line.startsWith("data:")) dataLines.push(line.slice(5).trim());
  }
  if (dataLines.length === 0) return null;
  try {
    return { event, data: JSON.parse(dataLines.join("\n")) } as StreamEvent;
  } catch {
    return null;
  }
}

/**
 * POST /api/verify/stream - calls onEvent each time an agent finishes.
 *
 * The browser's built-in EventSource only supports GET, but we need to POST the
 * claim, so we read the response body as a stream ourselves:
 * read bytes -> decode to text -> split on blank lines -> parse each event.
 */
export async function verifyStream(
  req: VerifyRequest,
  onEvent: (event: StreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const res = await fetch(`${API_URL}/api/verify/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
    body: JSON.stringify(req),
    signal,
  });
  if (!res.ok) throw new Error(await errorMessage(res));
  if (!res.body) throw new Error("The server sent no data.");

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");

    // Each complete event ends with a blank line ("\n\n").
    let boundary = buffer.indexOf("\n\n");
    while (boundary !== -1) {
      const parsed = parseSseBlock(buffer.slice(0, boundary));
      buffer = buffer.slice(boundary + 2);
      if (parsed) onEvent(parsed);
      boundary = buffer.indexOf("\n\n");
    }
  }
  const last = parseSseBlock(buffer.trim());
  if (last) onEvent(last);
}
