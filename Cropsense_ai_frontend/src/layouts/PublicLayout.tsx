import { Outlet } from "react-router-dom";
import { Link } from "react-router-dom";
import { Sprout } from "lucide-react";
import PublicNavbar from "../components/PublicNavbar";
import { useLanguage } from "../contexts/LanguageContext";

export default function PublicLayout() {
  const { t } = useLanguage();

  return (
    <div className="flex min-h-screen flex-col bg-white dark:bg-surface-900">
      <PublicNavbar />
      <main className="flex-1">
        <Outlet />
      </main>
      <footer className="border-t border-surface-200 bg-surface-50 dark:border-surface-800 dark:bg-surface-900">
        <div className="mx-auto flex max-w-[1200px] flex-col items-center justify-between gap-5 px-5 py-8 sm:flex-row sm:px-8">
          <Link to="/" className="flex items-center gap-2 text-sm font-semibold text-surface-700 dark:text-surface-200">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-white">
              <Sprout className="h-4 w-4" />
            </span>
            {t.appName}
          </Link>
          <p className="text-center text-xs text-surface-500 dark:text-surface-400">{t.footerText}</p>
          <div className="flex items-center gap-5 text-xs font-medium text-surface-500 dark:text-surface-400">
            <Link to="/sign-in" className="hover:text-primary-700 dark:hover:text-primary-400">{t.signInLink}</Link>
            <Link to="/sign-up" className="hover:text-primary-700 dark:hover:text-primary-400">{t.signUpLink}</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
