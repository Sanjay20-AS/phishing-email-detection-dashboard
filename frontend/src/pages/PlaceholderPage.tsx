import { BackendStatusCard } from "../components/BackendStatusCard";
import { useBackendHealth } from "../hooks/useBackendHealth";

interface PlaceholderPageProps {
  title: string;
  milestone: string;
  description: string;
  showHealthCard?: boolean;
}

export function PlaceholderPage({
  title,
  milestone,
  description,
  showHealthCard = false,
}: PlaceholderPageProps) {
  const { connectionState, data, error, lastCheckedAt, refresh } = useBackendHealth();

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
        <span className="inline-block rounded-md border border-cyan-500/30 bg-cyan-500/10 px-2.5 py-1 text-xs font-semibold text-cyan-300">
          {milestone}
        </span>
        <h1 className="mt-3 text-2xl font-bold text-slate-50">{title}</h1>
        <p className="mt-2 text-sm text-slate-300">{description}</p>
      </section>

      {showHealthCard && (
        <BackendStatusCard
          connectionState={connectionState}
          data={data}
          error={error}
          lastCheckedAt={lastCheckedAt}
          onRefresh={() => {
            void refresh();
          }}
        />
      )}
    </div>
  );
}
