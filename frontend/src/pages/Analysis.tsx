import { useMemo, useState } from "react";
import { api } from "../api"; import type { AnalysisResult } from "../types"; import { useAsync } from "../hooks";
import { Button, DataTable, ErrorMessage, InputField, LoadingIndicator, StatusBadge } from "../components/ui";
import { parseJurisdictions, validateAnalysis, type Errors } from "../validation";
export default function Analysis() {
  const [f, setF] = useState({ product: "", feature: "", jurisdictions: "" }); const [errs, setErrs] = useState<Errors>({});
  const [res, setRes] = useState<AnalysisResult | null>(null); const [sev, setSev] = useState(""); const [q, setQ] = useState("");
  const [prop, setProp] = useState(""); const [hrs, setHrs] = useState(""); const [verdict, setVerdict] = useState<string | null>(null);
  const { busy, error, run } = useAsync(); const input = () => ({ ...f, jurisdictions: parseJurisdictions(f.jurisdictions) });
  const set = (k: keyof typeof f) => (v: string) => setF((p) => ({ ...p, [k]: v }));
  const rows = useMemo(() => (res?.conflicts ?? []).filter((c) => (!sev || c.severity === sev) &&
    JSON.stringify(c).toLowerCase().includes(q.toLowerCase())).sort((a, b) => a.id.localeCompare(b.id)), [res, sev, q]);
  const submit = async () => { const e = validateAnalysis(f); setErrs(e); if (Object.keys(e).length) return; const r = await run(() => api.analyze(input())); if (r) setRes(r); };
  const download = async () => { const t = await run(() => api.report(input())); if (!t) return;
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([t], { type: "text/markdown" })); a.download = "lexforge-report.md"; a.click(); };
  const check = async () => { const r = await run(() => api.guard(prop, parseJurisdictions(f.jurisdictions), hrs ? Number(hrs) : null));
    if (r) setVerdict(r.accepted ? "Accepted: no mandatory right is weakened." : "Rejected: " + r.violations.join(" ")); };
  return <section aria-labelledby="h"><h1 id="h">Product analysis and conflict matrix</h1>
    <form noValidate onSubmit={(e) => { e.preventDefault(); submit(); }}>
      <InputField label="Product name" value={f.product} onChange={set("product")} error={errs.product} />
      <InputField label="Feature description" multiline value={f.feature} onChange={set("feature")} error={errs.feature} />
      <InputField label="Jurisdictions (comma-separated codes of uploaded documents)" value={f.jurisdictions} onChange={set("jurisdictions")} error={errs.jurisdictions} />
      <Button type="submit" busy={busy}>Run analysis</Button></form>
    <ErrorMessage message={error} /><LoadingIndicator show={busy} />
    {res && <>
      <p>{res.obligations.length} obligations, {res.conflicts.length} conflicts. {res.disclaimer}</p>
      <div><label htmlFor="sev">Filter severity</label><select id="sev" value={sev} onChange={(e) => setSev(e.target.value)}>
        <option value="">All</option><option>high</option><option>medium</option><option>low</option></select>
        <InputField label="Search conflicts" value={q} onChange={setQ} /></div>
      <DataTable caption="Conflict matrix" empty="No conflicts match." rows={rows} columns={[
        { header: "ID", render: (c) => c.id }, { header: "Severity", render: (c) => <StatusBadge status={c.severity} /> },
        { header: "Regulation A", render: (c) => <><strong>{c.regulation_a.doc_name} {c.regulation_a.section}</strong> ({c.regulation_a.jurisdiction}, v{c.regulation_a.version}): “{c.regulation_a.quote}”</> },
        { header: "Regulation B", render: (c) => <><strong>{c.regulation_b.doc_name} {c.regulation_b.section}</strong> ({c.regulation_b.jurisdiction}, v{c.regulation_b.version}): “{c.regulation_b.quote}”</> },
        { header: "Conflict", render: (c) => c.title }, { header: "Proposed resolution", render: (c) => c.resolution },
        { header: "Verification", render: (c) => <StatusBadge status={c.verification} /> }]} />
      <Button onClick={download} busy={busy}>Download report (Markdown)</Button>
      <form onSubmit={(e) => { e.preventDefault(); check(); }}><h2>Check a proposed workaround against mandatory rights</h2>
        <InputField label="Proposed workaround" multiline value={prop} onChange={setProp} />
        <InputField label="Proposed breach notification window (hours, optional)" type="number" value={hrs} onChange={setHrs} />
        <Button type="submit" busy={busy} disabled={!prop.trim()}>Check</Button>
        <p role="status">{verdict}</p></form></>}
  </section>;
}
