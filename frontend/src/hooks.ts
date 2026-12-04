import { useCallback, useState } from "react";
import { ApiError } from "./api";
export function useAsync() {
  const [busy, setBusy] = useState(false); const [error, setError] = useState<string | null>(null);
  const run = useCallback(async <T,>(fn: () => Promise<T>): Promise<T | undefined> => {
    setBusy(true); setError(null);
    try { return await fn(); } catch (e) { setError(e instanceof ApiError ? e.message : "Unexpected error."); }
    finally { setBusy(false); }
  }, []);
  return { busy, error, run };
}
