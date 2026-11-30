import { lazy, Suspense } from "react";
import { Routes, Route } from "react-router-dom";
import PublicLayout from "./layouts/PublicLayout";
import DashboardLayout from "./layouts/DashboardLayout";
import AuthLayout from "./layouts/AuthLayout";
import { ProtectedRoute, GuestRoute } from "./guards/RouteGuards";
import { Skeleton } from "./components/ui/Skeleton";

// ── Eager (critical path) ──────────────────────────────────────────────────
import Landing from "./pages/Landing";
import SignIn from "./features/auth/SignIn";
import SignUp from "./features/auth/SignUp";
import ForgotPassword from "./features/auth/ForgotPassword";
import ResetPassword from "./features/auth/ResetPassword";

// ── Lazy (dashboard features) ──────────────────────────────────────────────
const Dashboard = lazy(() => import("./pages/Dashboard"));
const DiseaseDetection = lazy(() => import("./pages/DiseaseDetection"));
const CropRecommendation = lazy(() => import("./pages/CropRecommendation"));
const FertilizerRecommendation = lazy(
  () => import("./pages/FertilizerRecommendation")
);
const YieldPrediction = lazy(() => import("./pages/YieldPrediction"));
const Irrigation = lazy(() => import("./pages/Irrigation"));
const Weather = lazy(() => import("./pages/Weather"));
const Reminders = lazy(() => import("./pages/Reminders"));
const Assistant = lazy(() => import("./pages/Assistant"));

function PageFallback() {
  return (
    <div className="p-8 space-y-4 max-w-3xl">
      <Skeleton className="h-9 w-56" />
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {Array.from({ length: 3 }).map((_, i) => (
          <Skeleton key={i} className="h-28 rounded-2xl" />
        ))}
      </div>
      <Skeleton className="h-56 rounded-2xl" />
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      {/* ── Public (landing) ── */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<Landing />} />
      </Route>

      {/* ── Guest-only: redirect authenticated users away ── */}
      <Route element={<GuestRoute />}>
        <Route element={<AuthLayout />}>
          <Route path="/sign-in" element={<SignIn />} />
          <Route path="/sign-up" element={<SignUp />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
        </Route>
      </Route>

      <Route element={<AuthLayout />}>
        <Route path="/reset-password" element={<ResetPassword />} />
      </Route>

      {/* ── Protected: redirect unauthenticated users to sign-in ── */}
      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route
            path="/dashboard"
            element={
              <Suspense fallback={<PageFallback />}>
                <Dashboard />
              </Suspense>
            }
          />
          <Route
            path="/disease-detection"
            element={
              <Suspense fallback={<PageFallback />}>
                <DiseaseDetection />
              </Suspense>
            }
          />
          <Route
            path="/crop-recommendation"
            element={
              <Suspense fallback={<PageFallback />}>
                <CropRecommendation />
              </Suspense>
            }
          />
          <Route
            path="/fertilizer-recommendation"
            element={
              <Suspense fallback={<PageFallback />}>
                <FertilizerRecommendation />
              </Suspense>
            }
          />
          <Route
            path="/yield-prediction"
            element={
              <Suspense fallback={<PageFallback />}>
                <YieldPrediction />
              </Suspense>
            }
          />
          <Route
            path="/irrigation"
            element={
              <Suspense fallback={<PageFallback />}>
                <Irrigation />
              </Suspense>
            }
          />
          <Route
            path="/weather"
            element={
              <Suspense fallback={<PageFallback />}>
                <Weather />
              </Suspense>
            }
          />
          <Route
            path="/reminders"
            element={
              <Suspense fallback={<PageFallback />}>
                <Reminders />
              </Suspense>
            }
          />
          <Route
            path="/assistant"
            element={
              <Suspense fallback={<PageFallback />}>
                <Assistant />
              </Suspense>
            }
          />
        </Route>
      </Route>
    </Routes>
  );
}
