import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from "react";
import type { AuthUser, AuthStatus } from "../features/auth/types";
import { authApi } from "../features/auth/authApi";

// ─── Context Shape ────────────────────────────────────────────────────────────

interface AuthContextType {
  user: AuthUser | null;
  status: AuthStatus;
  signOut: () => Promise<void>;
  /** Call after a successful sign-in or sign-up to update context */
  setUser: (user: AuthUser) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// ─── Provider ─────────────────────────────────────────────────────────────────

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUserState] = useState<AuthUser | null>(null);
  const [status, setStatus] = useState<AuthStatus>("loading");

  // Check session once on mount
  useEffect(() => {
    let cancelled = false;

    authApi
      .getSession()
      .then((sessionUser) => {
        if (!cancelled) {
          setUserState(sessionUser);
          setStatus(sessionUser ? "authenticated" : "unauthenticated");
        }
      })
      .catch(() => {
        if (!cancelled) {
          setUserState(null);
          setStatus("unauthenticated");
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const setUser = useCallback((u: AuthUser) => {
    setUserState(u);
    setStatus("authenticated");
  }, []);

  const signOut = useCallback(async () => {
    try {
      await authApi.signOut();
    } catch {
      // Best-effort sign-out; clear local state regardless
    } finally {
      setUserState(null);
      setStatus("unauthenticated");
    }
  }, []);

  return (
    <AuthContext.Provider value={{ user, status, signOut, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

// ─── Hook ─────────────────────────────────────────────────────────────────────

export function useAuth(): AuthContextType {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
