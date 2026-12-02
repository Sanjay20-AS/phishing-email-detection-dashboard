import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppRoutes } from "../App";
import { AuthProvider } from "../context/AuthContext";
import { fetchCurrentUser } from "../services/api";

function renderWithRouter(initialEntries: string[]) {
  return render(
    <MemoryRouter initialEntries={initialEntries}>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </MemoryRouter>
  );
}

const ADMIN_USER = {
  id: 1,
  username: "secadmin",
  email: "admin@example.test",
  role: "ADMIN" as const,
  is_active: true,
  created_at: "2026-12-02T00:00:00Z",
  updated_at: "2026-12-02T00:00:00Z",
};

const ANALYST_USER = {
  id: 2,
  username: "secanalyst",
  email: "analyst@example.test",
  role: "ANALYST" as const,
  is_active: true,
  created_at: "2026-12-02T00:00:00Z",
  updated_at: "2026-12-02T00:00:00Z",
};

describe("Milestone 5.1 Authentication & Layout", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    window.sessionStorage.clear();
  });

  it("validates required username and password fields on login", async () => {
    renderWithRouter(["/login"]);

    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Username is required.");

    fireEvent.change(screen.getByLabelText("Username"), { target: { value: "secanalyst" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Password is required.");
  });

  it("handles unsuccessful login with safe error message", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: "Invalid authentication credentials." }), {
        status: 401,
        headers: { "Content-Type": "application/json" },
      })
    );

    renderWithRouter(["/login"]);
    fireEvent.change(screen.getByLabelText("Username"), { target: { value: "baduser" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "wrongpass123" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Invalid authentication credentials."
    );
  });

  it("logs in successfully, injects Bearer token, and redirects to dashboard", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/login")) {
        return new Response(
          JSON.stringify({ access_token: "jwt-token-123", token_type: "bearer", expires_in: 1800 }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        );
      }
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      }
      return new Response(
        JSON.stringify({
          status: "healthy",
          application: "Phishing Email Detection Dashboard",
          version: "0.2.0",
          environment: "development",
          timestamp: "2026-12-02T00:00:00Z",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } }
      );
    });

    renderWithRouter(["/login"]);
    fireEvent.change(screen.getByLabelText("Username"), { target: { value: "secanalyst" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "AnalystPass123!" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));

    expect(await screen.findByText("Security Operations Dashboard")).toBeInTheDocument();
    expect(screen.getByText("secanalyst")).toBeInTheDocument();
    expect(screen.getByText("ANALYST")).toBeInTheDocument();

    const meCall = fetchMock.mock.calls.find(([u]) => String(u).endsWith("/api/v1/auth/me"));
    expect(meCall?.[1]?.headers).toMatchObject({ Authorization: "Bearer jwt-token-123" });
  });

  it("redirects unauthenticated users to /login", async () => {
    renderWithRouter(["/dashboard"]);
    expect(await screen.findByText("Security Operations Sign-In")).toBeInTheDocument();
  });

  it("enforces Admin vs Analyst navigation and route access", async () => {
    window.sessionStorage.setItem("phishguard_session_token", "analyst-jwt");
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderWithRouter(["/users"]);
    expect(await screen.findByText("Access Denied")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "User Management" })).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Audit Logs" })).not.toBeInTheDocument();
  });

  it("allows Admin access to User Management and clears session on logout", async () => {
    window.sessionStorage.setItem("phishguard_session_token", "admin-jwt");
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ADMIN_USER), { status: 200 });
      }
      if (url.endsWith("/api/v1/auth/logout")) {
        return new Response(JSON.stringify({ message: "Logged out" }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderWithRouter(["/users"]);
    expect(await screen.findByRole("heading", { name: "User Management" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Audit Logs" })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Logout" }));
    expect(await screen.findByText("Security Operations Sign-In")).toBeInTheDocument();
    expect(window.sessionStorage.getItem("phishguard_session_token")).toBeNull();
  });

  it("clears local session automatically on HTTP 401", async () => {
    window.sessionStorage.setItem("phishguard_session_token", "expired-jwt");
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify({ detail: "Invalid or expired token" }), {
          status: 401,
        });
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderWithRouter(["/dashboard"]);
    expect(await screen.findByText("Security Operations Sign-In")).toBeInTheDocument();
    await waitFor(() => {
      expect(window.sessionStorage.getItem("phishguard_session_token")).toBeNull();
    });
    await expect(fetchCurrentUser("expired-jwt")).rejects.toThrow();
  });
});
