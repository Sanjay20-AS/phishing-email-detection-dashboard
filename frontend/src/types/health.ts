export interface BackendHealthResponse {
  status: "healthy";
  application: string;
  version: string;
  environment: string;
  timestamp: string;
}

export type ConnectionState = "loading" | "connected" | "error";

export interface HealthCheckState {
  connectionState: ConnectionState;
  data: BackendHealthResponse | null;
  error: string | null;
  lastCheckedAt: string | null;
}
