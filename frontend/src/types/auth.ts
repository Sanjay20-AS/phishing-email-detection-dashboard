export type UserRole = "ADMIN" | "ANALYST";

export interface AuthUser {
  id: number;
  username: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface LogoutResponse {
  message: string;
}


export interface PaginatedUsersResponse {
  items: AuthUser[];
  total: number;
  page: number;
  page_size: number;
}

export interface AnalystCreateRequest {
  username: string;
  email: string;
  password: string;
}
