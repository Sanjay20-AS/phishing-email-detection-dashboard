import type {
  AnalysisDetailResponse,
  AnalysisStatsResponse,
  EmailAnalysisResponse,
  ManualEmailRequest,
  PaginatedAnalysisHistoryResponse,
  PaginatedAuditLogsResponse,
} from "../types/analysis";
import type {
  AnalystCreateRequest,
  AuthUser,
  LoginRequest,
  LogoutResponse,
  PaginatedUsersResponse,
  TokenResponse,
} from "../types/auth";
import type { BackendHealthResponse } from "../types/health";

const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";
const REQUEST_TIMEOUT_MS = 8000;

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL?.trim() || DEFAULT_API_BASE_URL
).replace(/\/+$/, "");

export class ApiError extends Error {
  readonly statusCode: number | null;

  constructor(message: string, statusCode: number | null = null) {
    super(message);
    this.name = "ApiError";
    this.statusCode = statusCode;
  }
}

type TokenProvider = () => string | null;
type UnauthorizedHandler = () => void;

let _getToken: TokenProvider = () => null;
let _onUnauthorized: UnauthorizedHandler = () => {};

export function configureApiAuth(
  getToken: TokenProvider,
  onUnauthorized: UnauthorizedHandler
): void {
  _getToken = getToken;
  _onUnauthorized = onUnauthorized;
}

interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "PUT" | "DELETE";
  body?: unknown;
  auth?: boolean;
  tokenOverride?: string;
  signal?: AbortSignal;
}

async function requestJson<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = "GET", body, auth = false, tokenOverride, signal: externalSignal } = options;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  const onExternalAbort = () => controller.abort();
  if (externalSignal) {
    if (externalSignal.aborted) {
      controller.abort();
    } else {
      externalSignal.addEventListener("abort", onExternalAbort, { once: true });
    }
  }

  const headers: Record<string, string> = {
    Accept: "application/json",
  };

  if (body !== undefined && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  if (auth) {
    const token = tokenOverride ?? _getToken();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  }

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body:
        body === undefined
          ? undefined
          : body instanceof FormData
            ? body
            : JSON.stringify(body),
      signal: controller.signal,
    });

    if (!response.ok) {
      if (response.status === 401 && auth && path !== "/api/v1/auth/login") {
        _onUnauthorized();
      }
      let detail = `Request failed with status ${response.status}`;
      try {
        const errorBody = (await response.json()) as { detail?: string };
        if (errorBody.detail) {
          detail = errorBody.detail;
        }
      } catch {
        // Ignore JSON parse failures on non-JSON error responses.
      }
      throw new ApiError(detail, response.status);
    }

    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    if (error instanceof DOMException && error.name === "AbortError") {
      if (externalSignal?.aborted) {
        throw error;
      }
      throw new ApiError("Request timed out. Please try again.");
    }
    throw new ApiError(
      "Unable to reach the backend API. Verify that FastAPI is running and CORS allows this origin."
    );
  } finally {
    window.clearTimeout(timeoutId);
    externalSignal?.removeEventListener("abort", onExternalAbort);
  }
}

export function fetchBackendHealth(signal?: AbortSignal): Promise<BackendHealthResponse> {
  return requestJson<BackendHealthResponse>("/api/v1/health", { signal });
}

export function loginUser(credentials: LoginRequest): Promise<TokenResponse> {
  return requestJson<TokenResponse>("/api/v1/auth/login", {
    method: "POST",
    body: credentials,
    auth: false,
  });
}

export function fetchCurrentUser(tokenOverride?: string): Promise<AuthUser> {
  return requestJson<AuthUser>("/api/v1/auth/me", {
    method: "GET",
    auth: true,
    tokenOverride,
  });
}

export function logoutUser(): Promise<LogoutResponse> {
  return requestJson<LogoutResponse>("/api/v1/auth/logout", {
    method: "POST",
    auth: true,
  });
}

export function fetchAnalysisStats(signal?: AbortSignal): Promise<AnalysisStatsResponse> {
  return requestJson<AnalysisStatsResponse>("/api/v1/analysis/stats", {
    method: "GET",
    auth: true,
    signal,
  });
}

export function uploadEmlFile(file: File): Promise<EmailAnalysisResponse> {
  const formData = new FormData();
  formData.append("file", file);
  return requestJson<EmailAnalysisResponse>("/api/v1/analysis/upload", {
    method: "POST",
    body: formData,
    auth: true,
  });
}

export function submitManualEmail(
  payload: ManualEmailRequest
): Promise<EmailAnalysisResponse> {
  return requestJson<EmailAnalysisResponse>("/api/v1/analysis/text", {
    method: "POST",
    body: payload,
    auth: true,
  });
}


export function fetchAnalysisHistory(
  page = 1,
  pageSize = 20,
  signal?: AbortSignal
): Promise<PaginatedAnalysisHistoryResponse> {
  return requestJson<PaginatedAnalysisHistoryResponse>(
    `/api/v1/analysis/?page=${page}&page_size=${pageSize}`,
    { method: "GET", auth: true, signal }
  );
}

export function fetchAnalysisDetail(
  analysisId: number,
  signal?: AbortSignal
): Promise<AnalysisDetailResponse> {
  return requestJson<AnalysisDetailResponse>(`/api/v1/analysis/${analysisId}`, {
    method: "GET",
    auth: true,
    signal,
  });
}

export function fetchUsers(
  page = 1,
  pageSize = 20,
  signal?: AbortSignal
): Promise<PaginatedUsersResponse> {
  return requestJson<PaginatedUsersResponse>(
    `/api/v1/users/?page=${page}&page_size=${pageSize}`,
    { method: "GET", auth: true, signal }
  );
}

export function createAnalystUser(payload: AnalystCreateRequest): Promise<AuthUser> {
  return requestJson<AuthUser>("/api/v1/users/", {
    method: "POST",
    body: payload,
    auth: true,
  });
}

export function updateUserStatus(userId: number, isActive: boolean): Promise<AuthUser> {
  return requestJson<AuthUser>(`/api/v1/users/${userId}/status`, {
    method: "PATCH",
    body: { is_active: isActive },
    auth: true,
  });
}

export function fetchAuditLogs(
  page = 1,
  pageSize = 20,
  signal?: AbortSignal
): Promise<PaginatedAuditLogsResponse> {
  return requestJson<PaginatedAuditLogsResponse>(
    `/api/v1/admin/audit-logs?page=${page}&page_size=${pageSize}`,
    { method: "GET", auth: true, signal }
  );
}
