import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ApiError, fetchAnalysisHistory } from "../services/api";
import type { AnalysisSummaryItem, RiskLevel } from "../types/analysis";

const LEVEL_BADGE: Record<RiskLevel, string> = {
  CRITICAL: "border-rose-500/40 bg-rose-500/15 text-rose-300",
  HIGH: "border-orange-500/40 bg-orange-500/15 text-orange-300",
  MEDIUM: "border-amber-500/40 bg-amber-500/15 text-amber-300",
  LOW: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
};

const PAGE_SIZE = 10;

export function HistoryPage() {
  const [items, setItems] = useState<AnalysisSummaryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [search, setSearch] = useState("");
  const [riskFilter, setRiskFilter] = useState<string>("ALL");
  const [classFilter, setClassFilter] = useState<string>("ALL");

  const loadHistory = useCallback(async (targetPage: number, signal?: AbortSignal) => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await fetchAnalysisHistory(targetPage, PAGE_SIZE, signal);
      if (!signal?.aborted) {
        setItems(res.items);
        setTotal(res.total);
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      setError(err instanceof ApiError ? err.message : "Failed to load analysis history.");
    } finally {
      if (!signal?.aborted) {
        setIsLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void loadHistory(page, controller.signal);
    return () => controller.abort();
  }, [loadHistory, page]);

  const filtered = items.filter((item) => {
    if (riskFilter !== "ALL" && item.final_risk_level !== riskFilter) {
      return false;
    }
    if (classFilter === "PHISHING" && item.ml_predicted_label !== 1) {
      return false;
    }
    if (classFilter === "BENIGN" && item.ml_predicted_label !== 0) {
      return false;
    }
    if (search.trim()) {
      const q = search.trim().toLowerCase();
      return (
        item.subject.toLowerCase().includes(q) ||
        item.sender_email.toLowerCase().includes(q)
      );
    }
    return true;
  });

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">Analysis History</h1>
          <p className="mt-1 text-xs text-slate-400">
            Metadata-only history ({total} total record{total === 1 ? "" : "s"}). Filters apply to
            the current page.
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            void loadHistory(page);
          }}
          disabled={isLoading}
          className="rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3.5 py-2 text-xs font-medium text-cyan-300 hover:bg-cyan-500/20 disabled:opacity-50"
        >
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 gap-3 rounded-xl border border-slate-800 bg-slate-900/70 p-4 sm:grid-cols-3">
        <input
          type="search"
          aria-label="Search subject or sender"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search subject or sender..."
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
        />
        <select
          aria-label="Filter by risk level"
          value={riskFilter}
          onChange={(e) => setRiskFilter(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-100 focus:border-cyan-500 focus:outline-none"
        >
          <option value="ALL">All Risk Levels</option>
          <option value="CRITICAL">CRITICAL</option>
          <option value="HIGH">HIGH</option>
          <option value="MEDIUM">MEDIUM</option>
          <option value="LOW">LOW</option>
        </select>
        <select
          aria-label="Filter by ML classification"
          value={classFilter}
          onChange={(e) => setClassFilter(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-100 focus:border-cyan-500 focus:outline-none"
        >
          <option value="ALL">All Classifications</option>
          <option value="PHISHING">Phishing (ML)</option>
          <option value="BENIGN">Benign (ML)</option>
        </select>
      </div>

      {isLoading && (
        <div role="status" className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
          Loading analysis history...
        </div>
      )}

      {!isLoading && error && (
        <div role="alert" className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-5 text-sm text-rose-200">
          {error}
        </div>
      )}

      {!isLoading && !error && filtered.length === 0 && (
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
          No analysis records match the current view.
        </div>
      )}

      {!isLoading && !error && filtered.length > 0 && (
        <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/70">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 bg-slate-950/60 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Subject</th>
                <th className="px-4 py-3">Sender</th>
                <th className="px-4 py-3">ML Class</th>
                <th className="px-4 py-3">Risk Score</th>
                <th className="px-4 py-3">Risk Level</th>
                <th className="px-4 py-3">Analyzed</th>
                <th className="px-4 py-3">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80 text-slate-200">
              {filtered.map((item) => (
                <tr key={item.id} className="hover:bg-slate-800/40">
                  <td className="px-4 py-3 font-mono text-slate-400">#{item.id}</td>
                  <td className="max-w-xs truncate px-4 py-3 font-medium">{item.subject}</td>
                  <td className="max-w-[180px] truncate px-4 py-3 text-slate-300">
                    {item.sender_email}
                  </td>
                  <td className="px-4 py-3">
                    {item.ml_predicted_label === 1
                      ? "Phishing"
                      : item.ml_predicted_label === 0
                        ? "Benign"
                        : "Unavailable"}
                  </td>
                  <td className="px-4 py-3 font-semibold">{item.final_risk_score}/100</td>
                  <td className="px-4 py-3">
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${LEVEL_BADGE[item.final_risk_level]}`}
                    >
                      {item.final_risk_level}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-400">
                    {new Date(item.created_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-3">
                    <Link
                      to={`/history/${item.id}`}
                      className="font-medium text-cyan-400 hover:text-cyan-300"
                    >
                      View
                    </Link>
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
