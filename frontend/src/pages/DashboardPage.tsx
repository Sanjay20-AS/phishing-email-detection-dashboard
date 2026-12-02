import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { BackendStatusCard } from "../components/BackendStatusCard";
import { useAuth } from "../context/AuthContext";
import { useBackendHealth } from "../hooks/useBackendHealth";
import { ApiError, fetchAnalysisStats } from "../services/api";
import type { AnalysisStatsResponse } from "../types/analysis";

const RISK_COLORS: Record<string, string> = {
  CRITICAL: "#ef4444",
  HIGH: "#f97316",
  MEDIUM: "#eab308",
  LOW: "#22c55e",
};

export function DashboardPage() {
  const { user } = useAuth();
  const health = useBackendHealth();

  const [stats, setStats] = useState<AnalysisStatsResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadStats = useCallback(async (signal?: AbortSignal) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchAnalysisStats(signal);
      if (!signal?.aborted) {
        setStats(data);
      }
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      setError(
        err instanceof ApiError
          ? err.message
          : "Failed to load dashboard statistics."
      );
    } finally {
      if (!signal?.aborted) {
        setIsLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void loadStats(controller.signal);
    return () => controller.abort();
  }, [loadStats]);

  const highAndCritical =
    (stats?.risk_level_counts?.HIGH ?? 0) + (stats?.risk_level_counts?.CRITICAL ?? 0);
  const benignCount = stats
    ? Math.max(0, stats.total_analyses - stats.ml_phishing_count)
    : 0;

  const riskChartData = [
    { level: "CRITICAL", count: stats?.risk_level_counts?.CRITICAL ?? 0 },
    { level: "HIGH", count: stats?.risk_level_counts?.HIGH ?? 0 },
    { level: "MEDIUM", count: stats?.risk_level_counts?.MEDIUM ?? 0 },
    { level: "LOW", count: stats?.risk_level_counts?.LOW ?? 0 },
  ];

  const classChartData = [
    { name: "Phishing (ML)", value: stats?.ml_phishing_count ?? 0, color: "#f97316" },
    { name: "Benign (ML)", value: benignCount, color: "#22c55e" },
  ];

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">
            Security Operations Dashboard
          </h1>
          <p className="mt-1 text-xs text-slate-400">
            Scope: {user?.role === "ADMIN" ? "All organization analyses" : "Your submitted analyses"}
          </p>
        </div>

        <button
          type="button"
          onClick={() => {
            void loadStats();
          }}
          disabled={isLoading}
          className="rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3.5 py-2 text-xs font-medium text-cyan-300 transition hover:bg-cyan-500/20 disabled:opacity-50"
        >
          {isLoading ? "Refreshing..." : "Refresh Stats"}
        </button>
      </div>

      {isLoading && (
        <div role="status" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((n) => (
            <div
              key={n}
              className="h-24 animate-pulse rounded-xl border border-slate-800 bg-slate-900/70"
            />
          ))}
        </div>
      )}

      {!isLoading && error && (
        <div
          role="alert"
          className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-5 text-sm text-rose-200"
        >
          <p className="font-semibold text-rose-300">Unable to Load Dashboard Statistics</p>
          <p className="mt-1">{error}</p>
        </div>
      )}

      {!isLoading && !error && stats && stats.total_analyses === 0 && (
        <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center">
          <h2 className="text-lg font-semibold text-slate-100">No Analyses Recorded Yet</h2>
          <p className="mt-2 text-sm text-slate-400">
            Submit an `.eml` file or email text to see live detection metrics and risk charts.
          </p>
          <Link
            to="/analysis"
            className="mt-4 inline-block rounded-lg bg-cyan-600 px-4 py-2 text-sm font-medium text-white hover:bg-cyan-500"
          >
            Analyze an Email
          </Link>
        </section>
      )}

      {!isLoading && !error && stats && stats.total_analyses > 0 && (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">Total Emails Analyzed</p>
              <p className="mt-2 text-3xl font-bold text-slate-50">{stats.total_analyses}</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">Phishing Detected (ML)</p>
              <p className="mt-2 text-3xl font-bold text-orange-400">{stats.ml_phishing_count}</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">Benign Classified (ML)</p>
              <p className="mt-2 text-3xl font-bold text-emerald-400">{benignCount}</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">High &amp; Critical Risk</p>
              <p className="mt-2 text-3xl font-bold text-rose-400">{highAndCritical}</p>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <h2 className="text-sm font-semibold text-slate-200">Risk Level Distribution</h2>
              <div className="mt-4 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={riskChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="level" stroke="#94a3b8" fontSize={12} />
                    <YAxis allowDecimals={false} stroke="#94a3b8" fontSize={12} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#0f172a",
                        borderColor: "#334155",
                        color: "#f8fafc",
                      }}
                    />
                    <Bar dataKey="count" name="Analyses">
                      {riskChartData.map((entry) => (
                        <Cell key={entry.level} fill={RISK_COLORS[entry.level]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <h2 className="text-sm font-semibold text-slate-200">
                Phishing vs. Benign Distribution (ML)
              </h2>
              <div className="mt-4 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={classChartData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      label
                    >
                      {classChartData.map((entry) => (
                        <Cell key={entry.name} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#0f172a",
                        borderColor: "#334155",
                        color: "#f8fafc",
                      }}
                    />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </section>
          </div>
        </>
      )}

      <BackendStatusCard
        connectionState={health.connectionState}
        data={health.data}
        error={health.error}
        lastCheckedAt={health.lastCheckedAt}
        onRefresh={() => {
          void health.refresh();
        }}
      />
    </div>
  );
}
