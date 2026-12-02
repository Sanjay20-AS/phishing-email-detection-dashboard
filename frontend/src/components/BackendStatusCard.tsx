import { API_BASE_URL } from "../services/api";
import type { BackendHealthResponse, ConnectionState } from "../types/health";

interface BackendStatusCardProps {
  connectionState: ConnectionState;
  data: BackendHealthResponse | null;
  error: string | null;
  lastCheckedAt: string | null;
  onRefresh: () => void;
}

export function BackendStatusCard({
  connectionState,
  data,
  error,
  lastCheckedAt,
  onRefresh,
}: BackendStatusCardProps) {
  const isLoading = connectionState === "loading";

  return (
    <section
      aria-labelledby="backend-status-heading"
      className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 shadow-lg shadow-slate-950/50"
    >
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
            Backend Connectivity
          </p>
          <h2 id="backend-status-heading" className="mt-1 text-lg font-semibold text-slate-100">
            FastAPI Service Health
          </h2>
        </div>

        <button
          type="button"
          onClick={onRefresh}
          disabled={isLoading}
          className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3.5 py-2 text-xs font-medium text-cyan-300 transition hover:bg-cyan-500/20 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isLoading ? "Checking..." : "Re-check Connection"}
        </button>
      </div>

      <div className="mt-5 space-y-4">
        {connectionState === "loading" && (
          <div className="rounded-lg border border-amber-500/20 bg-amber-500/5 p-4 text-sm text-amber-200">
            Contacting backend health endpoint at{" "}
            <code className="rounded bg-slate-800 px-1.5 py-0.5 text-xs text-amber-100">
              {API_BASE_URL}/api/v1/health
            </code>
            ...
          </div>
        )}

        {connectionState === "error" && (
          <div
            role="alert"
            className="rounded-lg border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200"
          >
            <p className="font-semibold text-rose-300">Backend Connection Failed</p>
            <p className="mt-1 text-rose-200/90">{error}</p>
            <p className="mt-2 text-xs text-rose-300/80">
              Target endpoint: <code>{API_BASE_URL}/api/v1/health</code>
            </p>
          </div>
        )}

        {connectionState === "connected" && data && (
          <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-200">
            <p className="font-semibold text-emerald-300">
              Connected to FastAPI Backend ({data.status})
            </p>
            <p className="mt-1 text-xs text-emerald-200/80">
              Live health response received from <code>{API_BASE_URL}/api/v1/health</code>.
            </p>
          </div>
        )}

        <dl className="grid grid-cols-1 gap-4 pt-2 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3.5">
            <dt className="text-xs text-slate-400">API Base URL</dt>
            <dd className="mt-1 truncate font-mono text-xs text-slate-200">{API_BASE_URL}</dd>
          </div>

          <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3.5">
            <dt className="text-xs text-slate-400">Reported Application</dt>
            <dd className="mt-1 text-sm font-medium text-slate-200">
              {data?.application ?? "Unavailable"}
            </dd>
          </div>

          <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3.5">
            <dt className="text-xs text-slate-400">Environment / Version</dt>
            <dd className="mt-1 text-sm font-medium text-slate-200">
              {data ? `${data.environment} (v${data.version})` : "Unavailable"}
            </dd>
          </div>

          <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3.5">
            <dt className="text-xs text-slate-400">Last Checked</dt>
            <dd className="mt-1 text-sm font-medium text-slate-200">
              {lastCheckedAt ?? "Pending"}
            </dd>
          </div>
        </dl>
      </div>
    </section>
  );
}
