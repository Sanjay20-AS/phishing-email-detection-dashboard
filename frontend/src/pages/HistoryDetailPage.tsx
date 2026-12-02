import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ApiError, fetchAnalysisDetail } from "../services/api";
import type { AnalysisDetailResponse, RiskLevel } from "../types/analysis";

const LEVEL_BADGE: Record<RiskLevel, string> = {
  CRITICAL: "border-rose-500/40 bg-rose-500/15 text-rose-300",
  HIGH: "border-orange-500/40 bg-orange-500/15 text-orange-300",
  MEDIUM: "border-amber-500/40 bg-amber-500/15 text-amber-300",
  LOW: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
};

export function HistoryDetailPage() {
  const { id } = useParams<{ id: string }>();
  const numericId = Number(id);
  const validId = Number.isInteger(numericId) && numericId > 0;

  const [detail, setDetail] = useState<AnalysisDetailResponse | null>(null);
  const [isLoading, setIsLoading] = useState(validId);
  const [error, setError] = useState<string | null>(
    validId ? null : "Invalid analysis identifier."
  );

  useEffect(() => {
    if (!validId) {
      return;
    }
    const controller = new AbortController();
    setIsLoading(true);
    setError(null);
    fetchAnalysisDetail(numericId, controller.signal)
      .then((res) => {
        if (!controller.signal.aborted) {
          setDetail(res);
        }
      })
      .catch((err) => {
        if (err instanceof DOMException && err.name === "AbortError") {
          return;
        }
        setError(
          err instanceof ApiError ? err.message : "Failed to load analysis details."
        );
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      });
    return () => controller.abort();
  }, [numericId, validId]);

  if (isLoading) {
    return (
      <div role="status" className="mx-auto max-w-5xl rounded-xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
        Loading analysis report...
      </div>
    );
  }

  if (error || !detail) {
    return (
      <div className="mx-auto max-w-3xl space-y-4">
        <div role="alert" className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-6 text-sm text-rose-200">
          {error ?? "Analysis record not found."}
        </div>
        <Link to="/history" className="inline-block text-xs font-medium text-cyan-400 hover:text-cyan-300">
          &larr; Back to Analysis History
        </Link>
      </div>
    );
  }

  const explanation =
    typeof detail.combined_decision?.explanation === "string"
      ? detail.combined_decision.explanation
      : "No explanation recorded.";

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link to="/history" className="text-xs font-medium text-cyan-400 hover:text-cyan-300">
            &larr; Back to Analysis History
          </Link>
          <h1 className="mt-2 text-2xl font-bold text-slate-50">{detail.subject}</h1>
          <p className="mt-1 text-xs text-slate-400">
            Analysis #{detail.id} • From: {detail.sender_email} •{" "}
            {new Date(detail.created_at).toLocaleString()}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <p className="text-xs text-slate-400">Final Combined Risk</p>
          <div className="mt-2 flex items-center gap-3">
            <span className="text-3xl font-bold text-slate-50">
              {detail.final_risk_score}/100
            </span>
            <span
              className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${LEVEL_BADGE[detail.final_risk_level]}`}
            >
              {detail.final_risk_level}
            </span>
          </div>
          <p className="mt-2 text-xs text-slate-400">Agreement: {detail.agreement_status}</p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <p className="text-xs text-slate-400">Rule-Based Heuristic Score</p>
          <div className="mt-2 flex items-center gap-3">
            <span className="text-3xl font-bold text-slate-50">
              {detail.rule_risk_score}/100
            </span>
            <span
              className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${LEVEL_BADGE[detail.rule_risk_level]}`}
            >
              {detail.rule_risk_level}
            </span>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <p className="text-xs text-slate-400">ML Phishing Probability</p>
          <p className="mt-2 text-3xl font-bold text-slate-50">
            {detail.ml_phishing_probability !== null
              ? `${Math.round(detail.ml_phishing_probability * 100)}%`
              : "Unavailable"}
          </p>
          <p className="mt-2 text-xs text-slate-400">Model v{detail.model_version}</p>
        </div>
      </div>

      <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
        <h2 className="text-sm font-semibold text-slate-200">Decision Explanation</h2>
        <p className="mt-2 text-sm text-slate-300">{explanation}</p>
      </section>

      <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
        <h2 className="text-sm font-semibold text-slate-200">
          Triggered Indicators ({detail.indicators.length})
        </h2>
        {detail.indicators.length === 0 ? (
          <p className="mt-2 text-sm text-slate-400">No rule-based indicators triggered.</p>
        ) : (
          <ul className="mt-3 space-y-3">
            {detail.indicators.map((ind) => (
              <li
                key={ind.id}
                className="rounded-lg border border-slate-800 bg-slate-950/60 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-sm font-semibold text-slate-100">
                    {ind.rule_id} — {ind.title}
                  </span>
                  <span
                    className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${LEVEL_BADGE[ind.severity]}`}
                  >
                    {ind.severity}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-300">{ind.description}</p>
                <p className="mt-1.5 font-mono text-xs text-slate-400">
                  Evidence: {ind.evidence}
                </p>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
