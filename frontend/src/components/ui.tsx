import type { ButtonHTMLAttributes, ReactNode } from "react";
import { useId } from "react";

export function Button({ busy, children, ...p }: ButtonHTMLAttributes<HTMLButtonElement> & { busy?: boolean }) {
  return <button {...p} disabled={busy || p.disabled} aria-busy={busy}>{busy ? "Working…" : children}</button>;
}
interface FieldProps { label: string; value: string; onChange: (v: string) => void; error?: string; multiline?: boolean; type?: string }
export function InputField({ label, value, onChange, error, multiline, type = "text" }: FieldProps) {
  const id = useId(), eid = `${id}-e`;
  const common = { id, value, "aria-invalid": !!error, "aria-describedby": error ? eid : undefined };
  return <div>
    <label htmlFor={id}>{label}</label>
    {multiline ? <textarea rows={5} {...common} onChange={(e) => onChange(e.target.value)} />
      : <input type={type} {...common} onChange={(e) => onChange(e.target.value)} />}
    {error && <p id={eid} className="err">{error}</p>}
  </div>;
}
const ICON: Record<string, string> = { verified: "✔", unresolved: "?", rejected: "✖", high: "▲", medium: "◆", low: "●" };
export function StatusBadge({ status }: { status: string }) {
  return <span className={`badge ${status}`}><span aria-hidden="true">{ICON[status] ?? ""} </span>{status}</span>;
}
export const ErrorMessage = ({ message }: { message: string | null }) => message ? <p role="alert" className="alert">{message}</p> : null;
export const LoadingIndicator = ({ show }: { show: boolean }) => <p role="status" aria-live="polite">{show ? "Loading…" : ""}</p>;
export const EmptyState = ({ children }: { children: ReactNode }) => <p>{children}</p>;
export interface Column<T> { header: string; render: (row: T) => ReactNode }
export function DataTable<T>({ caption, columns, rows, empty }: { caption: string; columns: Column<T>[]; rows: T[]; empty: string }) {
  if (!rows.length) return <EmptyState>{empty}</EmptyState>;
  return <div className="wrap" tabIndex={0} role="region" aria-label={caption}><table><caption>{caption}</caption>
    <thead><tr>{columns.map((c) => <th scope="col" key={c.header}>{c.header}</th>)}</tr></thead>
    <tbody>{rows.map((r, i) => <tr key={i}>{columns.map((c) => <td key={c.header}>{c.render(r)}</td>)}</tr>)}</tbody></table></div>;
}
