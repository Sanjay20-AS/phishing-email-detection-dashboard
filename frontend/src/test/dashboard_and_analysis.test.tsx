import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppRoutes } from "../App";
import { AuthProvider } from "../context/AuthContext";

vi.mock("recharts", async () => {
  const actual = await vi.importActual<typeof import("recharts")>("recharts");
  return {
    ...actual,
    ResponsiveContainer: ({ children }: { children: React.ReactNode }) => (
      <div style={{ width: 400, height: 250 }}>{children}</div>
    ),
  };
});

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

describe("Milestone 5.2 Dashboard & Email Analysis", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    window.sessionStorage.clear();
  });

  it("renders dashboard statistics and charts", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      if (url.endsWith("/api/v1/analysis/stats")) {
        return new Response(
          JSON.stringify({
            total_analyses: 12,
            average_risk_score: 48.5,
            risk_level_counts: { LOW: 4, MEDIUM: 3, HIGH: 3, CRITICAL: 2 },
            ml_phishing_count: 7,
          }),
          { status: 200 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/dashboard");
    expect(await screen.findByText("12")).toBeInTheDocument();
    expect(screen.getByText("Risk Level Distribution")).toBeInTheDocument();
    expect(screen.getByText("Phishing vs. Benign Distribution (ML)")).toBeInTheDocument();
  });

  it("renders empty dashboard state when total_analyses is 0", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      if (url.endsWith("/api/v1/analysis/stats")) {
        return new Response(
          JSON.stringify({
            total_analyses: 0,
            average_risk_score: 0,
            risk_level_counts: {},
            ml_phishing_count: 0,
          }),
          { status: 200 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/dashboard");
    expect(await screen.findByText("No Analyses Recorded Yet")).toBeInTheDocument();
  });

  it("validates .eml file extension and submits valid .eml upload", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      if (url.endsWith("/api/v1/analysis/upload")) {
        return new Response(
          JSON.stringify({
            status: "processed",
            analysis_id: 42,
            email_metadata: {
              sender: "billing@ap-invoices.test",
              sender_display_name: null,
              recipient: null,
              reply_to: null,
              return_path: null,
              subject: "Overdue Invoice",
              has_html: false,
              attachment_count: 0,
              content_type: "text/plain",
            },
            features: {
              normalized_text: "Overdue Invoice",
              urls: [],
              url_count: 0,
              sender_domain: "ap-invoices.test",
            },
            risk_assessment: {
              rule_risk_score: 48,
              rule_risk_level: "HIGH",
              rule_indicators: [
                {
                  rule_id: "CNT_003",
                  category: "CONTENT",
                  title: "Financial or invoice pressure",
                  description: "Invoice pressure",
                  severity: "MEDIUM",
                  evidence: "invoice",
                  confidence: 0.7,
                },
              ],
              rule_category_breakdown: { CONTENT: 18 },
              ml_prediction: {
                available: true,
                predicted_label: 1,
                predicted_class: "phishing",
                phishing_probability: 0.92,
                model_version: "1.0.0",
                error_reason: null,
              },
              final_risk_score: 68,
              final_risk_level: "HIGH",
              agreement_status: "AGREE_PHISHING",
              explanation: "Final HIGH risk (score 68/100).",
            },
            message: "Email parsed successfully",
          }),
          { status: 200 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/analysis");
    const fileInput = await screen.findByLabelText(/Select \.eml Email File/i);

    const badFile = new File(["hello"], "notes.txt", { type: "text/plain" });
    fireEvent.change(fileInput, { target: { files: [badFile] } });
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Only .eml email files are supported."
    );

    const goodFile = new File(["From: a@b.test\r\n\r\nHi"], "sample.eml", {
      type: "message/rfc822",
    });
    fireEvent.change(fileInput, { target: { files: [goodFile] } });
    fireEvent.click(screen.getByRole("button", { name: "Analyze .eml File" }));

    expect(await screen.findByText("68/100")).toBeInTheDocument();
    expect(screen.getByText("48/100")).toBeInTheDocument();
    expect(screen.getByText("92%")).toBeInTheDocument();
    expect(screen.getByText("AGREE_PHISHING")).toBeInTheDocument();
    expect(screen.getByText(/CNT_003/)).toBeInTheDocument();
  });

  it("validates manual email form and handles submission", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/auth/me")) {
        return new Response(JSON.stringify(ANALYST_USER), { status: 200 });
      }
      if (url.endsWith("/api/v1/analysis/text")) {
        return new Response(
          JSON.stringify({
            status: "processed",
            analysis_id: 43,
            email_metadata: {
              sender: "sam@personal.test",
              sender_display_name: null,
              recipient: null,
              reply_to: null,
              return_path: null,
              subject: "Dinner",
              has_html: false,
              attachment_count: 0,
              content_type: "text/plain",
            },
            features: {
              normalized_text: "Dinner",
              urls: [],
              url_count: 0,
              sender_domain: "personal.test",
            },
            risk_assessment: {
              rule_risk_score: 0,
              rule_risk_level: "LOW",
              rule_indicators: [],
              rule_category_breakdown: {},
              ml_prediction: {
                available: true,
                predicted_label: 0,
                predicted_class: "benign",
                phishing_probability: 0.05,
                model_version: "1.0.0",
                error_reason: null,
              },
              final_risk_score: 2,
              final_risk_level: "LOW",
              agreement_status: "AGREE_BENIGN",
              explanation: "Final LOW risk (score 2/100).",
            },
            message: "Email parsed successfully",
          }),
          { status: 200 }
        );
      }
      return new Response(JSON.stringify({ status: "healthy" }), { status: 200 });
    });

    renderAuthed("/analysis");
    fireEvent.click(await screen.findByRole("button", { name: "Manual Email Text" }));

    fireEvent.click(screen.getByRole("button", { name: "Analyze Email Text" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Sender, subject, and email body are required."
    );

    fireEvent.change(screen.getByLabelText("Sender"), { target: { value: "sam@personal.test" } });
    fireEvent.change(screen.getByLabelText("Subject"), { target: { value: "Dinner" } });
    fireEvent.change(screen.getByLabelText("Email Body"), { target: { value: "See you at 7!" } });
    fireEvent.click(screen.getByRole("button", { name: "Analyze Email Text" }));

    expect(await screen.findByText("2/100")).toBeInTheDocument();
    expect(screen.getByText("AGREE_BENIGN")).toBeInTheDocument();
    expect(window.sessionStorage.getItem("phishguard_session_token")).toBe("test-jwt");
  });
});
