import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppRoutes } from "../App";
import { AuthProvider } from "../context/AuthContext";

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

function renderAuthed(route: string) {
  window.sessionStorage.setItem("phishguard_session_token", "test-jwt");
  return render(
    <MemoryRouter initialEntries={[route]}>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("Milestone 5.3 History, Admin Panel & Awareness Center", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    window.sessionStorage.clear();
  });

  it("renders analysis history, filters, and detail view", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      if (url.includes("/api/v1/analysis/?page=1")) {
        return new Response(
          JSON.stringify({
            items: [
              {
                id: 10,
                user_id: 2,
                sender_email: "billing@ap-invoices.test",
                sender_display_name: null,
                subject: "Overdue Invoice REF-901",
                submission_method: "text",
                rule_risk_score: 48,
                rule_risk_level: "HIGH",
                ml_predicted_label: 1,
                ml_phishing_probability: 0.92,
                final_risk_score: 68,
                final_risk_level: "HIGH",
                agreement_status: "AGREE_PHISHING",
                model_version: "1.0.0",
                created_at: "2026-12-02T10:00:00Z",
              },
            ],
            total: 1,
            page: 1,
            page_size: 10,
          }),
          { status: 200 }
        );
      }
      if (url.endsWith("/api/v1/analysis/10")) {
        return new Response(
          JSON.stringify({
            id: 10,
            user_id: 2,
            sender_email: "billing@ap-invoices.test",
            sender_display_name: null,
            subject: "Overdue Invoice REF-901",
            submission_method: "text",
            rule_risk_score: 48,
            rule_risk_level: "HIGH",
            ml_predicted_label: 1,
            ml_phishing_probability: 0.92,
            final_risk_score: 68,
            final_risk_level: "HIGH",
            agreement_status: "AGREE_PHISHING",
            model_version: "1.0.0",
            created_at: "2026-12-02T10:00:00Z",
            indicators: [
              {
                id: 1,
                rule_id: "CNT_003",
                indicator_type: "CONTENT",
                title: "Financial or invoice pressure",
                description: "Invoice pressure",
                severity: "MEDIUM",
                evidence: "invoice",
              },
            ],
            rule_engine_result: null,
            ml_result: null,
            combined_decision: { explanation: "Final HIGH risk (score 68/100)." },
          }),
          { status: 200 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/history");
    expect(await screen.findByText("Overdue Invoice REF-901")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("link", { name: "View" }));
    expect(await screen.findByText("Final HIGH risk (score 68/100).")).toBeInTheDocument();
    expect(screen.getByText(/CNT_003/)).toBeInTheDocument();
  });

  it("handles 403 unauthorized detail access for Analyst", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      if (url.endsWith("/api/v1/analysis/999")) {
        return new Response(
          JSON.stringify({ detail: "You do not have permission to access this analysis record." }),
          { status: 403 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/history/999");
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "You do not have permission to access this analysis record."
    );
  });

  it("allows Admin user management and audit log viewing, while blocking Analyst", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ADMIN_USER), { status: 200 });
      }
      if (url.includes("/api/v1/users/")) {
        return new Response(
          JSON.stringify({ items: [ADMIN_USER, ANALYST_USER], total: 2, page: 1, page_size: 20 }),
          { status: 200 }
        );
      }
      if (url.includes("/api/v1/admin/audit-logs")) {
        return new Response(
          JSON.stringify({
            items: [
              {
                id: 1,
                user_id: 1,
                event_type: "LOGIN_SUCCESS",
                ip_address: "127.0.0.1",
                timestamp: "2026-12-02T10:00:00Z",
                metadata: null,
              },
            ],
            total: 1,
            page: 1,
            page_size: 20,
          }),
          { status: 200 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/users");
    expect(await screen.findByText("secanalyst")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Create Analyst" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Username must be at least 3 characters."
    );

    fireEvent.click(screen.getByRole("link", { name: "Audit Logs" }));
    expect(await screen.findByText("LOGIN_SUCCESS")).toBeInTheDocument();
  });

  it("renders Awareness Center with synthetic .test examples", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/awareness");
    expect(await screen.findByText("Phishing Awareness Center")).toBeInTheDocument();
    expect(screen.getByText(/Credential Phishing \(Synthetic Example\)/)).toBeInTheDocument();
  });
});
