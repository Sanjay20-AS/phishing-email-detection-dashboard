import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useBackendHealth } from "../hooks/useBackendHealth";
import type { UserRole } from "../types/auth";

interface NavItem {
  label: string;
  to: string;
  roles: UserRole[];
}

const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", to: "/dashboard", roles: ["ADMIN", "ANALYST"] },
  { label: "Email Analysis", to: "/analysis", roles: ["ADMIN", "ANALYST"] },
  { label: "Analysis History", to: "/history", roles: ["ADMIN", "ANALYST"] },
  { label: "User Management", to: "/users", roles: ["ADMIN"] },
  { label: "Audit Logs", to: "/audit-logs", roles: ["ADMIN"] },
  { label: "Awareness Center", to: "/awareness", roles: ["ADMIN", "ANALYST"] },
];

export function AppLayout() {
  const { user, logout } = useAuth();
  const { connectionState } = useBackendHealth();
  const navigate = useNavigate();
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const visibleItems = NAV_ITEMS.filter((item) =>
    user ? item.roles.includes(user.role) : false
  );

  async function handleLogout() {
    await logout();
    navigate("/login", { replace: true });
  }

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      {/* Sidebar */}
      <aside
        className={`${
          mobileNavOpen ? "fixed inset-y-0 left-0 z-40 block" : "hidden"
        } w-64 shrink-0 border-r border-slate-800 bg-slate-900/95 md:block`}
      >
        <div className="flex h-16 items-center gap-3 border-b border-slate-800 px-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-cyan-500/30 bg-cyan-500/10 text-cyan-400">
            <svg
              className="h-4 w-4"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              aria-hidden="true"
            >
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z" />
            </svg>
          </div>
          <span className="text-sm font-semibold tracking-tight text-slate-100">
            PhishGuard SOC
          </span>
        </div>

        <nav aria-label="Main navigation" className="space-y-1 p-4">
          {visibleItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileNavOpen(false)}
              className={({ isActive }) =>
                `block rounded-lg px-3.5 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? "bg-cyan-500/15 text-cyan-300 border border-cyan-500/30"
                    : "text-slate-300 hover:bg-slate-800/80 hover:text-slate-100"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {/* Main Column */}
      <div className="flex flex-1 flex-col min-w-0">
        <header className="flex h-16 items-center justify-between border-b border-slate-800 bg-slate-900/80 px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileNavOpen((prev) => !prev)}
              aria-label="Toggle navigation menu"
              className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs text-slate-200 md:hidden"
            >
              Menu
            </button>
            <span className="text-sm font-medium text-slate-300">
              Phishing Email Detection &amp; Awareness Dashboard
            </span>
          </div>

          <div className="flex items-center gap-3">
            <span
              className={`hidden sm:inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs ${
                connectionState === "connected"
                  ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                  : connectionState === "loading"
                    ? "border-amber-500/30 bg-amber-500/10 text-amber-300"
                    : "border-rose-500/30 bg-rose-500/10 text-rose-300"
              }`}
            >
              <span className="h-1.5 w-1.5 rounded-full bg-current" />
              {connectionState === "connected"
                ? "API Online"
                : connectionState === "loading"
                  ? "Checking API"
                  : "API Offline"}
            </span>

            {user && (
              <div className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950/70 px-3 py-1.5 text-xs">
                <span className="font-medium text-slate-200">{user.username}</span>
                <span className="rounded bg-cyan-500/15 px-1.5 py-0.5 text-[11px] font-semibold text-cyan-300">
                  {user.role}
                </span>
              </div>
            )}

            <button
              type="button"
              onClick={() => {
                void handleLogout();
              }}
              className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-rose-500/40 hover:bg-rose-500/10 hover:text-rose-200"
            >
              Logout
            </button>
          </div>
        </header>

        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
