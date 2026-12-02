import { useCallback, useEffect, useState } from "react";
import { ApiError, fetchAuditLogs } from "../services/api";
import type { AuditLogItem } from "../types/analysis";

export function AuditLogsPage() {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [eventFilter, setEventFilter] = useState("ALL");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadLogs = useCallback(async (targetPage: number, signal?: AbortSignal) => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await fetchAuditLogs(targetPage, 20, signal);
      if (!signal?.aborted) {
        setLogs(res.items);
        setTotal(res.total);
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      setError(err instanceof ApiError ? err.message : "Failed to load audit logs.");
    } finally {
      if (!signal?.aborted) {
        setIsLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void loadLogs(page, controller.signal);
    return () => controller.abort();
  }, [loadLogs, page]);

  const filtered = logs.filter(
    (item) => eventFilter === "ALL" || item.event_type === eventFilter
  );
  const totalPages = Math.max(1, Math.ceil(total / 20));

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">Security Audit Logs</h1>
          <p className="mt-1 text-xs text-slate-400">
            Read-only immutable security events ({total} total).
          </p>
        </div>

        <select
          aria-label="Filter by event type"
          value={eventFilter}
          onChange={(e) => setEventFilter(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-100"
        >
          <option value="ALL">All Events</option>
          <option value="LOGIN_SUCCESS">LOGIN_SUCCESS</option>
          <option value="LOGIN_FAILURE">LOGIN_FAILURE</option>
          <option value="ANALYST_CREATED">ANALYST_CREATED</option>
          <option value="ACCOUNT_ACTIVATED">ACCOUNT_ACTIVATED</option>
          <option value="ACCOUNT_DEACTIVATED">ACCOUNT_DEACTIVATED</option>
          <option value="EMAIL_ANALYZED">EMAIL_ANALYZED</option>
        </select>
      </div>

      {isLoading && (
        <div role="status" className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
          Loading audit logs...
        </div>
      )}

      {!isLoading && error && (
        <div role="alert" className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-5 text-sm text-rose-200">
          {error}
        </div>
      )}

      {!isLoading && !error && filtered.length === 0 && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
          No audit log entries found.
        </div>
      )}

      {!isLoading && !error && filtered.length > 0 && (
        <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/70">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 bg-slate-950/60 text-slate-400">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">Event</th>
                <th className="px-4 py-3">User ID</th>
                <th className="px-4 py-3">IP Address</th>
                <th className="px-4 py-3">Metadata</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80 text-slate-200">
              {filtered.map((entry) => (
                <tr key={entry.id}>
                  <td className="px-4 py-3 text-slate-400">
                    {new Date(entry.timestamp).toLocaleString()}
                  </td>
                  <td className="px-4 py-3 font-mono font-semibold text-cyan-300">
                    {entry.event_type}
                  </td>
                  <td className="px-4 py-3">{entry.user_id ?? "—"}</td>
                  <td className="px-4 py-3 font-mono text-slate-300">
                    {entry.ip_address ?? "—"}
                  </td>
                  <td className="px-4 py-3 font-mono text-[11px] text-slate-400">
                    {entry.metadata ? JSON.stringify(entry.metadata) : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>
          Page {page} of {totalPages}
        </span>
        <div className="flex gap-2">
          <button
            type="button"
            disabled={page <= 1 || isLoading}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-slate-200 disabled:opacity-40"
          >
            Previous
          </button>
          <button
            type="button"
            disabled={page >= totalPages || isLoading}
            onClick={() => setPage((p) => p + 1)}
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-slate-200 disabled:opacity-40"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
