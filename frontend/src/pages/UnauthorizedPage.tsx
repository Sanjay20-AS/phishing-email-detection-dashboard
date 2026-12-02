import { Link } from "react-router-dom";

export function UnauthorizedPage() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center">
      <div className="max-w-md rounded-xl border border-rose-500/30 bg-slate-900/80 p-8 text-center">
        <p className="text-xs font-semibold uppercase tracking-wider text-rose-400">
          403 Forbidden
        </p>
        <h1 className="mt-2 text-xl font-bold text-slate-50">Access Denied</h1>
        <p className="mt-2 text-sm text-slate-300">
          Your account role does not have permission to access this administrative section.
        </p>
        <Link
          to="/dashboard"
          className="mt-5 inline-block rounded-lg bg-cyan-600 px-4 py-2 text-sm font-medium text-white hover:bg-cyan-500"
        >
          Return to Dashboard
        </Link>
      </div>
    </div>
  );
}
