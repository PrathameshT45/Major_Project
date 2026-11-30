import type {
  ApiError,
  AuthUser,
  ForgotPasswordPayload,
  ForgotPasswordResult,
  ResetPasswordPayload,
  SignInPayload,
  SignUpPayload,
} from "./types";

const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  ""
).replace(/\/$/, "");
const TIMEOUT_MS = 15_000;

function buildError(
  code: ApiError["code"],
  message?: string,
  fieldErrors?: ApiError["fieldErrors"],
): ApiError {
  return { code, message: message ?? code, fieldErrors };
}

function validationErrors(detail: unknown): Record<string, string> | undefined {
  if (!Array.isArray(detail)) return undefined;

  const errors: Record<string, string> = {};
  for (const item of detail) {
    if (!item || typeof item !== "object") continue;
    const location = (item as { loc?: unknown[] }).loc;
    const message = (item as { msg?: unknown }).msg;
    if (!Array.isArray(location) || typeof message !== "string") continue;
    const field = location[location.length - 1];
    if (typeof field === "string") errors[field] = message;
  }
  return Object.keys(errors).length ? errors : undefined;
}

async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      credentials: "include",
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });
  } catch (error) {
    window.clearTimeout(timeoutId);
    if (error instanceof DOMException && error.name === "AbortError") {
      throw buildError("TIMEOUT");
    }
    throw buildError("NETWORK_ERROR");
  }
  window.clearTimeout(timeoutId);

  const text = await response.text();
  let body: unknown = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = null;
    }
  }

  if (response.status === 204) return undefined as T;
  if (!response.ok) {
    const detail =
      body && typeof body === "object" && "detail" in body
        ? (body as { detail: unknown }).detail
        : null;
    const detailObject =
      detail && typeof detail === "object" && !Array.isArray(detail)
        ? (detail as {
            code?: string;
            message?: string;
            field_errors?: Record<string, string>;
          })
        : null;
    const fieldErrors = detailObject?.field_errors ?? validationErrors(detail);
    const code = detailObject?.code;

    if (code === "EMAIL_TAKEN") throw buildError("EMAIL_TAKEN", detailObject?.message, fieldErrors);
    if (code === "INVALID_CREDENTIALS") {
      throw buildError("INVALID_CREDENTIALS", detailObject?.message, fieldErrors);
    }
    if (code === "SESSION_EXPIRED") {
      throw buildError("SESSION_EXPIRED", detailObject?.message, fieldErrors);
    }
    if (code === "RESET_TOKEN_INVALID") {
      throw buildError("RESET_TOKEN_INVALID", detailObject?.message, fieldErrors);
    }
    if (code === "PASSWORD_UNCHANGED") {
      throw buildError("PASSWORD_UNCHANGED", detailObject?.message, fieldErrors);
    }
    if (fieldErrors) {
      throw buildError(
        "FIELD_ERRORS",
        detailObject?.message ?? "Please correct the highlighted fields.",
        fieldErrors,
      );
    }
    if (response.status === 401) throw buildError("INVALID_CREDENTIALS");
    throw buildError(
      "GENERIC",
      detailObject?.message ??
        (typeof detail === "string" ? detail : undefined),
    );
  }

  return body as T;
}

export const authApi = {
  async getSession(): Promise<AuthUser | null> {
    try {
      const data = await request<{ user: AuthUser }>("/api/auth/me");
      return data.user ?? null;
    } catch (error) {
      const apiError = error as ApiError;
      if (
        apiError.code === "SESSION_EXPIRED" ||
        apiError.code === "INVALID_CREDENTIALS"
      ) {
        return null;
      }
      throw error;
    }
  },

  async signIn(payload: SignInPayload): Promise<AuthUser> {
    const data = await request<{ user: AuthUser }>("/api/auth/signin", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    return data.user;
  },

  async signUp(payload: SignUpPayload): Promise<AuthUser> {
    const data = await request<{ user: AuthUser }>("/api/auth/signup", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    return data.user;
  },

  async signOut(): Promise<void> {
    await request<void>("/api/auth/signout", { method: "POST" });
  },

  async forgotPassword(payload: ForgotPasswordPayload): Promise<ForgotPasswordResult> {
    const data = await request<{ reset_url?: string }>("/api/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    return { resetUrl: data?.reset_url };
  },

  async resetPassword(payload: ResetPasswordPayload): Promise<void> {
    await request<void>("/api/auth/reset-password", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};
