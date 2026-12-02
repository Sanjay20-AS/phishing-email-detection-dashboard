import type { ConnectionState } from "../types/health";

interface HeaderProps {
  appTitle: string;
  connectionState: ConnectionState;
}

const STATUS_BADGE_CONFIG: Record<
  ConnectionState,
  { label: string; dotClass: string; badgeClass: string }
> = {
  loading: {
    label: "Checking API...",
    dotClass: "bg-amber-400 animate-pulse",
    badgeClass: "border-amber-500/30 bg-amber-500/10 text-amber-300",
  },
  connected: {
    label: "API Connected",
    dotClass: "bg-emerald-400",
    badgeClass: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
  },
  error: {
    label: "API Unavailable",
    dotClass: "bg-rose-400",
    badgeClass: "border-rose-500/30 bg-rose-500/10 text-rose-300",
  },
};

export function Header({ appTitle, connectionState }: HeaderProps) {
  const badge = STATUS_BADGE_CONFIG[connectionState];

  return (
    <header className="border-b border-slate-800/80 bg-slate-900/80 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-6 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-cyan-500/30 bg-cyan-500/10 text-cyan-400">
            <svg
              className="h-5 w-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z" />
              <path d="m9 12 2 2 4-4" />
            </svg>
          </div>
          <div>
            <h1 className="text-base font-semibold tracking-tight text-slate-100 sm:text-lg">
              {appTitle}
            </h1>
            <p className="text-xs text-slate-400">
              Security Operations &amp; Phishing Awareness Platform
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span className="rounded-md border border-slate-700 bg-slate-800/80 px-2.5 py-1 text-xs font-medium text-slate-300">
            Phase 1 Foundation
          </span>
          <span
            className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium ${badge.badgeClass}`}
          >
            <span className={`h-2 w-2 rounded-full ${badge.dotClass}`} />
            {badge.label}
          </span>
        </div>
      </div>
    </header>
  );
}
