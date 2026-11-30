import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { Skeleton } from "../components/ui/Skeleton";

/**
 * ProtectedRoute — Redirects unauthenticated users to sign-in.
 * Stores the attempted URL in router state so the user is returned there
 * after signing in. Shows a skeleton while session is loading.
 */
export function ProtectedRoute() {
  const { status } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return <AppSkeleton />;
  }

  if (status === "unauthenticated") {
    return (
      <Navigate
        to="/sign-in"
        state={{ from: location }}   // ← router state, NOT query string
        replace
      />
    );
  }

  return <Outlet />;
}

/**
 * GuestRoute — Redirects authenticated users away from auth pages.
 * Sends them to the originally-requested route, or /dashboard.
 */
export function GuestRoute() {
  const { status } = useAuth();
  const location = useLocation();
  const from = (location.state as { from?: Location } | null)?.from?.pathname;

  if (status === "loading") {
    return <AuthSkeleton />;
  }

  if (status === "authenticated") {
    return <Navigate to={from ?? "/dashboard"} replace />;
  }

  return <Outlet />;
}

// ─── Skeleton Screens ─────────────────────────────────────────────────────────

function AppSkeleton() {
  return (
    <div className="min-h-screen bg-surface-50 dark:bg-surface-900">
      {/* Navbar skeleton */}
      <div className="sticky top-0 z-40 h-16 border-b border-surface-200 dark:border-surface-800 bg-white/80 dark:bg-surface-900/80 backdrop-blur-md" />

      <div className="flex">
        {/* Sidebar skeleton */}
        <aside className="hidden lg:block w-60 h-[calc(100vh-4rem)] border-r border-surface-200 dark:border-surface-800 bg-white dark:bg-surface-900 p-4 space-y-3">
          {Array.from({ length: 8 }).map((_, i) => (
            <Skeleton key={i} className="h-9 w-full" />
          ))}
        </aside>

        {/* Main content skeleton */}
        <main className="flex-1 p-6 lg:p-8">
          <div className="max-w-6xl mx-auto space-y-6">
            <Skeleton className="h-9 w-56" />
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-32 rounded-2xl" />
              ))}
            </div>
            <Skeleton className="h-64 rounded-2xl" />
          </div>
        </main>
      </div>
    </div>
  );
}

function AuthSkeleton() {
  return (
    <div className="min-h-screen bg-surface-100 dark:bg-surface-900 flex items-center justify-center">
      <div className="w-full max-w-md p-8 space-y-4">
        <Skeleton className="h-8 w-48 mx-auto" />
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-12 w-full" />
        <Skeleton className="h-12 w-full" />
      </div>
    </div>
  );
}
