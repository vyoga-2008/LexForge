export interface AnalysisForm { product: string; feature: string; jurisdictions: string }
export type Errors = Partial<Record<keyof AnalysisForm, string>>;
export const parseJurisdictions = (s: string) => s.split(",").map((x) => x.trim()).filter(Boolean);
export function validateAnalysis(f: AnalysisForm): Errors {
  const e: Errors = {};
  if (!f.product.trim()) e.product = "Product name is required.";
  if (f.feature.trim().length < 10) e.feature = "Describe the feature in at least 10 characters.";
  if (parseJurisdictions(f.jurisdictions).length === 0) e.jurisdictions = "Enter at least one jurisdiction code.";
  return e;
}
export const ALLOWED_EXT = [".pdf", ".docx", ".txt"];
export const isAllowedFile = (name: string) => ALLOWED_EXT.some((x) => name.toLowerCase().endsWith(x));
