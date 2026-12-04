import { useEffect, useState } from "react";
import { api } from "../api"; import type { Doc } from "../types"; import { useAsync } from "../hooks";
import { Button, ErrorMessage, InputField, LoadingIndicator } from "../components/ui";
export default function Amendments() {
  const [docs, setDocs] = useState<Doc[]>([]); const [id, setId] = useState(""); const [text, setText] = useState("");
  const [out, setOut] = useState<Record<string, any> | null>(null); const { busy, error, run } = useAsync();
  useEffect(() => { run(api.documents).then((d) => d && setDocs(d)); }, [run]);
  return <section aria-labelledby="h"><h1 id="h">Amendment simulator</h1>
    <p>Simulated amendment text is stored as a new version; the original is preserved. It is not real legislation.</p>
    <form onSubmit={(e) => { e.preventDefault(); run(() => api.amend(Number(id), text)).then((r) => r && setOut(r)); }}>
      <label htmlFor="doc">Document to amend</label>
      <select id="doc" value={id} onChange={(e) => setId(e.target.value)}><option value="">Select…</option>
        {docs.map((d) => <option key={d.id} value={d.id}>{d.name} v{d.version} ({d.jurisdiction})</option>)}</select>
      <InputField label="Full amended text (Article/Section headings required)" multiline value={text} onChange={setText} />
      <Button type="submit" busy={busy} disabled={!id || !text.trim()}>Apply and re-evaluate</Button></form>
    <ErrorMessage message={error} /><LoadingIndicator show={busy} />
    {out && <div role="region" aria-label="Amendment impact" tabIndex={0}>
      <p>Version {out.original_version} → {out.new_version}. Original preserved: {String(out.original_preserved)}. Conflicts {out.conflicts_before} → {out.conflicts_after}.</p>
      <h2>Changes</h2><ul>{out.changes.map((c: any, i: number) => <li key={i}>{c.change}: {c.text}</li>)}</ul>
      <h2>Affected obligations</h2><ul>{[...out.obligations_added.map((o: any) => ["added", o]), ...out.obligations_removed.map((o: any) => ["removed", o])]
        .map(([k, o]: any, i: number) => <li key={i}>{k}: {o.section}, {o.quote}</li>)}</ul></div>}
  </section>;
}
