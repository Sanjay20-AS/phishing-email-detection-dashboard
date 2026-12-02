import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./components/AppLayout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { LoginPage } from "./pages/LoginPage";
import { PlaceholderPage } from "./pages/PlaceholderPage";
import { UnauthorizedPage } from "./pages/UnauthorizedPage";

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route
          path="/dashboard"
          element={
            <PlaceholderPage
              title="Security Operations Dashboard"
              milestone="Milestone 5.2 — Planned"
              description="Overview analytics, risk distributions, and recent detection summaries will be implemented in Milestone 5.2."
              showHealthCard
            />
          }
        />
        <Route
          path="/analysis"
          element={
            <PlaceholderPage
              title="Email Analysis"
              milestone="Milestone 5.3 — Planned"
              description="The .eml upload and manual email submission workflow will be implemented in Milestone 5.3."
            />
          }
        />
        <Route
          path="/history"
          element={
            <PlaceholderPage
              title="Analysis History"
              milestone="Milestone 5.4 — Planned"
              description="Searchable, paginated analysis history and detailed inspection reports will be implemented in Milestone 5.4."
            />
          }
        />
        <Route
          path="/users"
          element={
            <ProtectedRoute allowedRoles={["ADMIN"]}>
              <PlaceholderPage
                title="User Management"
                milestone="Milestone 5.5 — Planned"
                description="Administrator user creation and account activation controls will be implemented in Milestone 5.5."
              />
            </ProtectedRoute>
          }
        />
        <Route
          path="/audit-logs"
          element={
            <ProtectedRoute allowedRoles={["ADMIN"]}>
              <PlaceholderPage
                title="Security Audit Logs"
                milestone="Milestone 5.5 — Planned"
                description="Administrator security audit log viewer will be implemented in Milestone 5.5."
              />
            </ProtectedRoute>
          }
        />
        <Route
          path="/awareness"
          element={
            <PlaceholderPage
              title="Phishing Awareness Center"
              milestone="Milestone 5.5 — Planned"
              description="Security awareness guidance and phishing indicator training will be implemented in Milestone 5.5."
            />
          }
        />
        <Route path="/unauthorized" element={<UnauthorizedPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
