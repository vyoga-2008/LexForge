import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api"; import type { Doc } from "../types"; import { useAsync } from "../hooks";
import { Button, DataTable, ErrorMessage, InputField, LoadingIndicator } from "../components/ui";
import { isAllowedFile } from "../validation";
type Hit = Awaited<ReturnType<typeof api.search>>[number];
export default function Repository() {
  const [docs, setDocs] = useState<Doc[]>([]); const [hits, setHits] = useState<Hit[]>([]);
  const [j, setJ] = useState(""); const [q, setQ] = useState(""); const [synth, setSynth] = useState(false);
  const [localErr, setLocalErr] = useState<string | null>(null); const file = useRef<HTMLInputElement>(null);
  const { busy, error, run } = useAsync();
  const load = useCallback(() => run(api.documents).then((d) => d && setDocs(d)), [run]);
  useEffect(() => { load(); }, [load]);
  const upload = async () => {
    const f = file.current?.files?.[0];
    if (!f) return setLocalErr("Choose a file first.");
    if (!isAllowedFile(f.name)) return setLocalErr("Only PDF, DOCX or TXT files are accepted.");
    if (!j.trim()) return setLocalErr("Jurisdiction code is required.");
    setLocalErr(null); await run(() => api.upload(f, j.trim(), synth)); load();
  };
  return <section aria-labelledby="h"><h1 id="h">Legal repository</h1>
    <form onSubmit={(e) => { e.preventDefault(); upload(); }}><h2>Upload</h2>
      <label htmlFor="file">Legal document (PDF, DOCX, TXT)</label><input id="file" type="file" ref={file} accept=".pdf,.docx,.txt" />
      <InputField label="Jurisdiction code (e.g. EU)" value={j} onChange={setJ} />
      <label><input type="checkbox" checked={synth} onChange={(e) => setSynth(e.target.checked)} /> Mark as synthetic / test text</label>
      <Button type="submit" busy={busy}>Upload</Button></form>
    <ErrorMessage message={localErr ?? error} /><LoadingIndicator show={busy} />
    <DataTable caption="Stored document versions" empty="No documents uploaded."
      columns={[{ header: "Name", render: (d) => d.name }, { header: "Jurisdiction", render: (d) => d.jurisdiction },
        { header: "Version", render: (d) => d.version }, { header: "Type", render: (d) => (d.synthetic ? "Synthetic" : "Uploaded") }]} rows={docs} />
    <form onSubmit={(e) => { e.preventDefault(); run(() => api.search(q, j)).then((h) => h && setHits(h)); }}><h2>Search provisions</h2>
      <InputField label="Query" value={q} onChange={setQ} /><Button type="submit" busy={busy} disabled={!q.trim()}>Search</Button></form>
    <DataTable caption="Search results (original statutory text)" empty="No matching provisions."
      columns={[{ header: "Source", render: (h) => `${h.name} v${h.version} (${h.jurisdiction})` }, { header: "Section", render: (h) => h.label },
        { header: "Text", render: (h) => h.text }]} rows={hits} />
  </section>;
}
