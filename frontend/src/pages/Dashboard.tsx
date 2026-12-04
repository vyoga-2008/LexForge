import { useEffect, useState } from "react";
import { api } from "../api"; import type { Doc } from "../types"; import { useAsync } from "../hooks";
import { ErrorMessage, LoadingIndicator, EmptyState } from "../components/ui";
export default function Dashboard() {
  const [docs, setDocs] = useState<Doc[]>([]); const { busy, error, run } = useAsync();
  useEffect(() => { run(api.documents).then((d) => d && setDocs(d)); }, [run]);
  const byJ = docs.reduce<Record<string, number>>((m, d) => ({ ...m, [d.jurisdiction]: (m[d.jurisdiction] ?? 0) + 1 }), {});
  return <section aria-labelledby="h"><h1 id="h">Dashboard</h1>
    <p>LexForge output is a compliance-engineering draft, not formal legal advice.</p>
    <LoadingIndicator show={busy} /><ErrorMessage message={error} />
    {docs.length === 0 ? <EmptyState>No documents yet. Upload legal text in the Repository.</EmptyState> :
      <><p>Document versions stored (live data): <strong>{docs.length}</strong>. Synthetic: {docs.filter((d) => d.synthetic).length}.</p>
      <h2>Jurisdiction distribution</h2><ul>{Object.entries(byJ).map(([j, n]) => <li key={j}>{j}: {n}</li>)}</ul></>}
  </section>;
}
