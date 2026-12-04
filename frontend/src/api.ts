import type { AnalysisInput, AnalysisResult, Doc } from "./types";
const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
export class ApiError extends Error {}
async function call<T>(path: string, init: RequestInit = {}, parse: "json" | "text" = "json"): Promise<T> {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 30000);
  try {
    const r = await fetch(BASE + path, { ...init, signal: ctl.signal });
    if (!r.ok) {
      const body = await r.json().catch(() => ({}));
      const d = body.detail;
      throw new ApiError(typeof d === "string" ? d : `Request failed (${r.status}).`);
    }
    return (parse === "json" ? r.json() : r.text()) as Promise<T>;
  } catch (e) {
    if (e instanceof ApiError) throw e;
    throw new ApiError("Cannot reach the LexForge server. Check that the backend is running.");
  } finally { clearTimeout(timer); }
}
const json = (b: unknown): RequestInit => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b) });
export const api = {
  documents: () => call<Doc[]>("/documents"),
  upload: (file: File, jurisdiction: string, synthetic: boolean) => {
    const f = new FormData(); f.append("file", file); f.append("jurisdiction", jurisdiction); f.append("synthetic", String(synthetic));
    return call<Doc>("/documents", { method: "POST", body: f });
  },
  search: (q: string, j: string) => call<{ label: string; name: string; jurisdiction: string; version: number; text: string; score: number }[]>(
    `/search?q=${encodeURIComponent(q)}${j ? `&jurisdiction=${encodeURIComponent(j)}` : ""}`),
  analyze: (i: AnalysisInput) => call<AnalysisResult>("/analyze", json(i)),
  report: (i: AnalysisInput) => call<string>("/report", json(i), "text"),
  guard: (resolution: string, jurisdictions: string[], hours: number | null) =>
    call<{ accepted: boolean; violations: string[] }>("/guard", json({ resolution, jurisdictions, notification_hours: hours })),
  amend: (doc_id: number, new_text: string) => call<Record<string, any>>("/amendments", json({ doc_id, new_text })),
};
