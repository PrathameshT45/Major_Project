// ─── Auth Domain Types ────────────────────────────────────────────────────────

export type AuthStatus = "loading" | "authenticated" | "unauthenticated";

export interface AuthUser {
  id: string;
  email: string;
  name: string;
}

// ─── Form Payloads ────────────────────────────────────────────────────────────

export interface SignInPayload {
  email: string;
  password: string;
  remember: boolean;
}

export interface SignUpPayload {
  name: string;
  email: string;
  password: string;
  agreedToTerms: boolean;
}

export interface ForgotPasswordPayload {
  email: string;
}

export interface ResetPasswordPayload {
  token: string;
  password: string;
}

// ─── Form Errors (field-level + form-level) ────────────────────────────────────

export type SignInErrors = Partial<Record<keyof Omit<SignInPayload, "remember">, string> & { form: string }>;
export type SignUpErrors = Partial<
  Record<keyof SignUpPayload | "confirmPassword", string> & { form: string }
>;
export type ForgotPasswordErrors = Partial<{ email: string; form: string }>;
export type ResetPasswordErrors = Partial<{ password: string; confirmPassword: string; form: string }>;

// ─── API Response Shapes ──────────────────────────────────────────────────────

export interface AuthResponse {
  user: AuthUser;
}

export interface ForgotPasswordResult {
  resetUrl?: string;
}

export interface ApiError {
  code:
    | "INVALID_CREDENTIALS"
    | "EMAIL_TAKEN"
    | "SESSION_EXPIRED"
    | "RESET_TOKEN_INVALID"
    | "PASSWORD_UNCHANGED"
    | "NETWORK_ERROR"
    | "TIMEOUT"
    | "FIELD_ERRORS"
    | "GENERIC";
  message: string;
  fieldErrors?: Partial<Record<string, string>>;
}
