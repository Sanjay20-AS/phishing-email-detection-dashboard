import type { EmailAnalysisResponse, RiskLevel } from "../types/analysis";

interface AnalysisResultViewProps {
  result: EmailAnalysisResponse;
  onReset: () => void;
}

const LEVEL_BADGE: Record<RiskLevel, string> = {
  CRITICAL: "border-rose-500/40 bg-rose-500/15 text-rose-300",
  HIGH: "border-orange-500/40 bg-orange-500/15 text-orange-300",
  MEDIUM: "border-amber-500/40 bg-amber-500/15 text-amber-300",
  LOW: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
};

export function AnalysisResultView({ result, onReset }: AnalysisResultViewProps) {
  const { email_metadata: meta, features, risk_assessment: risk } = result;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900/80 p-6">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
            Analysis Complete {result.analysis_id ? `• ID #${result.analysis_id}` : ""}
          </p>
          <h2 className="mt-1 text-xl font-bold text-slate-50">{meta.subject}</h2>
          <p className="mt-1 text-xs text-slate-400">
            From: <span className="text-slate-200">{meta.sender}</span>
            {meta.recipient ? ` • To: ${meta.recipient}` : ""}
          </p>
        </div>

        <button
          type="button"
          onClick={onReset}
          className="rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-4 py-2 text-xs font-semibold text-cyan-300 transition hover:bg-cyan-500/20"
        >
          Analyze Another Email
        </button>
      </div>

      {risk && (
        <>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">Final Combined Risk Score</p>
              <div className="mt-2 flex items-center gap-3">
                <span className="text-3xl font-bold text-slate-50">
                  {risk.final_risk_score}/100
                </span>
                <span
                  className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${LEVEL_BADGE[risk.final_risk_level]}`}
                >
                  {risk.final_risk_level}
                </span>
              </div>
              <p className="mt-2 text-xs text-slate-400">
                Agreement: <span className="font-mono text-slate-200">{risk.agreement_status}</span>
              </p>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">Rule-Based Heuristic Score</p>
              <div className="mt-2 flex items-center gap-3">
                <span className="text-3xl font-bold text-slate-50">
                  {risk.rule_risk_score}/100
                </span>
                <span
                  className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${LEVEL_BADGE[risk.rule_risk_level]}`}
                >
                  {risk.rule_risk_level}
                </span>
              </div>
              <p className="mt-2 text-xs text-slate-400">
                Heuristic severity score (not a calibrated probability).
              </p>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
              <p className="text-xs text-slate-400">ML Phishing Probability</p>
              {risk.ml_prediction.available && risk.ml_prediction.phishing_probability !== null ? (
                <>
                  <div className="mt-2 flex items-center gap-3">
                    <span className="text-3xl font-bold text-slate-50">
                      {Math.round(risk.ml_prediction.phishing_probability * 100)}%
                    </span>
                    <span className="rounded-full border border-slate-700 bg-slate-800 px-2.5 py-0.5 text-xs font-semibold uppercase text-slate-200">
                      {risk.ml_prediction.predicted_class}
                    </span>
                  </div>
                  <p className="mt-2 text-xs text-slate-400">
                    Model v{risk.ml_prediction.model_version} — statistical estimate, not certainty.
                  </p>
                </>
              ) : (
                <p className="mt-2 text-sm text-amber-300">
                  Unavailable ({risk.ml_prediction.error_reason ?? "Model offline"})
                </p>
              )}
            </div>
          </div>

          <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <h3 className="text-sm font-semibold text-slate-200">Decision Explanation</h3>
            <p className="mt-2 text-sm text-slate-300">{risk.explanation}</p>
          </section>

          <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <h3 className="text-sm font-semibold text-slate-200">
              Triggered Detection Indicators ({risk.rule_indicators.length})
            </h3>
            {risk.rule_indicators.length === 0 ? (
              <p className="mt-2 text-sm text-slate-400">No rule-based indicators triggered.</p>
            ) : (
              <ul className="mt-3 space-y-3">
                {risk.rule_indicators.map((ind) => (
                  <li
                    key={ind.rule_id}
                    className="rounded-lg border border-slate-800 bg-slate-950/60 p-4"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-sm font-semibold text-slate-100">
                        {ind.rule_id} — {ind.title}
                      </span>
                      <div className="flex items-center gap-2">
                        <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] text-slate-300">
                          {ind.category}
                        </span>
                        <span
                          className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${LEVEL_BADGE[ind.severity]}`}
                        >
                          {ind.severity}
                        </span>
                      </div>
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
        </>
      )}

      <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
        <h3 className="text-sm font-semibold text-slate-200">
          Extracted URLs ({features.url_count})
        </h3>
        {features.urls.length === 0 ? (
          <p className="mt-2 text-sm text-slate-400">No URLs extracted.</p>
        ) : (
          <ul className="mt-3 space-y-2">
            {features.urls.map((u) => (
              <li
                key={u.url}
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-800 bg-slate-950/60 px-3.5 py-2 text-xs"
              >
                <code className="break-all text-slate-200">{u.url}</code>
                <span className="text-slate-400">
                  {u.is_ip_address ? "IP Host" : u.domain ?? "Unknown domain"}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
