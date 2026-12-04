export interface Doc { id: number; name: string; jurisdiction: string; version: number; synthetic: number }
export interface Ref { doc_id: number; doc_name: string; jurisdiction: string; version: number; section: string; quote: string }
export interface Conflict { id: string; title: string; severity: "high" | "medium" | "low"; regulation_a: Ref; regulation_b: Ref; resolution: string; verification: "verified" | "unresolved" | "rejected" }
export interface Obligation extends Ref { topic: string; deadline_hours: number | null }
export interface AnalysisResult { obligations: Obligation[]; conflicts: Conflict[]; disclaimer: string }
export interface AnalysisInput { product: string; feature: string; jurisdictions: string[] }
