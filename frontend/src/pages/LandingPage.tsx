import { BackendStatusCard } from "../components/BackendStatusCard";
import { Header } from "../components/Header";
import { useBackendHealth } from "../hooks/useBackendHealth";

const APP_TITLE =
  import.meta.env.VITE_APP_TITLE?.trim() || "Phishing Email Detection & Awareness Dashboard";

const FOUNDATION_CAPABILITIES = [
  "FastAPI backend foundation with versioned /api/v1/health endpoint",
  "Environment-driven CORS & API base URL configuration",
  "React + TypeScript + Vite + Tailwind CSS dashboard shell",
  "Centralized API client with loading and failure state handling",
];

const DEFERRED_MODULES = [
  {
    name: "Email Ingestion & Header Parser",
    phase: "Planned — Future Phase",
    summary: "Raw .eml parsing, SPF/DKIM/DMARC inspection, and URL extraction.",
  },
  {
    name: "Hybrid Detection Engine (Rules + ML)",
    phase: "Planned — Future Phase",
    summary: "Heuristic phishing rules paired with trained NLP/ML classification models.",
  },
  {
    name: "Analyst Auth & Persistence",
    phase: "Planned — Future Phase",
    summary: "PostgreSQL storage, JWT authentication, and investigation history.",
  },
  {
    name: "Security Awareness Analytics",
    phase: "Planned — Future Phase",
    summary: "Trend reporting, threat indicators, and end-user awareness guidance.",
  },
];

export function LandingPage() {
  const { connectionState, data, error, lastCheckedAt, refresh } = useBackendHealth();

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <Header appTitle={APP_TITLE} connectionState={connectionState} />

      <main className="mx-auto max-w-6xl space-y-8 px-6 py-10">
        <section className="rounded-xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-slate-950 p-6 sm:p-8">
          <p className="text-xs font-semibold uppercase tracking-widest text-cyan-400">
            Environment &amp; Architecture Foundation
          </p>
          <h2 className="mt-2 text-2xl font-bold tracking-tight text-slate-50 sm:text-3xl">
            Workspace Ready for Phishing Threat Analysis
          </h2>
          <p className="mt-3 max-w-3xl text-sm leading-relaxed text-slate-300">
            This Phase 1 shell establishes the local full-stack runtime between the React
            dashboard and the FastAPI service. Detection workflows, database storage, and analyst
            authentication are intentionally deferred to upcoming phases.
          </p>
        </section>

        <BackendStatusCard
          connectionState={connectionState}
          data={data}
          error={error}
          lastCheckedAt={lastCheckedAt}
          onRefresh={() => {
            void refresh();
          }}
        />

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <section className="rounded-xl border border-slate-800 bg-slate-900/60 p-6">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
              Active Phase 1 Scope
            </h3>
            <ul className="mt-4 space-y-3 text-sm text-slate-300">
              {FOUNDATION_CAPABILITIES.map((item) => (
                <li key={item} className="flex items-start gap-2.5">
                  <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-cyan-400" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </section>

          <section className="rounded-xl border border-slate-800 bg-slate-900/60 p-6">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
              Deferred Architecture Modules
            </h3>
            <div className="mt-4 space-y-3">
              {DEFERRED_MODULES.map((module) => (
                <div
                  key={module.name}
                  className="rounded-lg border border-slate-800/90 bg-slate-950/60 p-3.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-medium text-slate-200">{module.name}</span>
                    <span className="rounded border border-slate-700 bg-slate-800/70 px-2 py-0.5 text-[11px] text-slate-400">
                      {module.phase}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-400">{module.summary}</p>
                </div>
              ))}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
