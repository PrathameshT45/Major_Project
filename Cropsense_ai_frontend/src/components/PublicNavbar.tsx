import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Check, ChevronDown, Globe, Menu, Sprout, X } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useLanguage, type Language } from "../contexts/LanguageContext";

const LANGUAGE_OPTIONS: { code: Language; native: string; label: string }[] = [
  { code: "en", native: "English", label: "English" },
  { code: "kn", native: "ಕನ್ನಡ", label: "Kannada" },
  { code: "mr", native: "मराठी", label: "Marathi" },
  { code: "hi", native: "हिंदी", label: "Hindi" },
];

export default function PublicNavbar() {
  const { t, language, setLanguage } = useLanguage();
  const { status } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [languageOpen, setLanguageOpen] = useState(false);
  const languageRef = useRef<HTMLDivElement>(null);
  const currentLanguage = LANGUAGE_OPTIONS.find((item) => item.code === language);
  const primaryLink = status === "authenticated" ? "/dashboard" : "/sign-up";

  useEffect(() => {
    if (!languageOpen) return;
    const closeOnOutsideClick = (event: MouseEvent) => {
      if (!languageRef.current?.contains(event.target as Node)) setLanguageOpen(false);
    };
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === "Escape") setLanguageOpen(false);
    };
    document.addEventListener("mousedown", closeOnOutsideClick);
    document.addEventListener("keydown", closeOnEscape);
    return () => {
      document.removeEventListener("mousedown", closeOnOutsideClick);
      document.removeEventListener("keydown", closeOnEscape);
    };
  }, [languageOpen]);

  return (
    <header className="sticky top-0 z-50 border-b border-surface-200/80 bg-white/90 backdrop-blur-xl dark:border-surface-800 dark:bg-surface-900/90">
      <div className="mx-auto flex h-[72px] max-w-[1200px] items-center justify-between px-5 sm:px-8">
        <Link to="/" className="group flex items-center gap-2.5" aria-label={`${t.appName} ${t.home}`}>
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary-600 text-white shadow-sm transition-transform group-hover:-rotate-6">
            <Sprout className="h-5 w-5" />
          </span>
          <span>
            <span className="block text-[19px] font-bold leading-none tracking-tight text-surface-900 dark:text-white">
              {t.appName}
            </span>
            <span className="mt-1 hidden text-[10px] font-semibold uppercase tracking-[0.2em] text-primary-700 sm:block dark:text-primary-400">
              {t.appTagline}
            </span>
          </span>
        </Link>

        <div className="flex items-center gap-2 sm:gap-3">
          <div className="relative hidden sm:block" ref={languageRef}>
            <button
              type="button"
              onClick={() => setLanguageOpen((open) => !open)}
              className="flex min-h-10 items-center gap-2 rounded-xl border border-surface-200 px-3 text-sm font-medium text-surface-700 transition-colors hover:bg-surface-50 dark:border-surface-700 dark:text-surface-200 dark:hover:bg-surface-800"
              aria-haspopup="listbox"
              aria-expanded={languageOpen}
            >
              <Globe className="h-4 w-4 text-surface-400" />
              {currentLanguage?.native}
              <ChevronDown className={`h-3.5 w-3.5 transition-transform ${languageOpen ? "rotate-180" : ""}`} />
            </button>
            {languageOpen && (
              <div role="listbox" aria-label={t.navLanguage} className="absolute right-0 mt-2 w-48 rounded-2xl border border-surface-200 bg-white p-1.5 shadow-xl dark:border-surface-700 dark:bg-surface-800">
                {LANGUAGE_OPTIONS.map((option) => (
                  <button
                    key={option.code}
                    type="button"
                    role="option"
                    aria-selected={language === option.code}
                    onClick={() => {
                      setLanguage(option.code);
                      setLanguageOpen(false);
                    }}
                    className="flex min-h-11 w-full items-center justify-between rounded-xl px-3 text-left text-sm text-surface-700 hover:bg-primary-50 dark:text-surface-200 dark:hover:bg-surface-700"
                  >
                    <span>
                      <span className="block font-medium">{option.native}</span>
                      <span className="block text-xs text-surface-400">{option.label}</span>
                    </span>
                    {language === option.code && <Check className="h-4 w-4 text-primary-600" />}
                  </button>
                ))}
              </div>
            )}
          </div>

          <Link
            to={primaryLink}
            className="hidden min-h-11 items-center gap-2 rounded-xl bg-primary-600 px-4 text-sm font-semibold text-white shadow-sm transition-all hover:-translate-y-0.5 hover:bg-primary-700 hover:shadow-lg sm:inline-flex"
          >
            {status === "authenticated" ? t.openDashboard : t.startFreeTrial}
            <ArrowRight className="h-4 w-4" />
          </Link>

          <button
            type="button"
            onClick={() => setMobileOpen((open) => !open)}
            className="flex h-11 w-11 items-center justify-center rounded-xl text-surface-700 hover:bg-surface-100 lg:hidden dark:text-surface-200 dark:hover:bg-surface-800"
            aria-expanded={mobileOpen}
            aria-controls="mobile-navigation"
            aria-label={mobileOpen ? t.closeNavigation : t.openNavigation}
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div id="mobile-navigation" className="border-t border-surface-200 bg-white px-5 py-5 lg:hidden dark:border-surface-800 dark:bg-surface-900">
          <div className="flex flex-wrap items-center gap-1.5">
            <Globe className="ml-2 mr-1 h-4 w-4 text-surface-400" />
            {LANGUAGE_OPTIONS.map((option) => (
              <button
                key={option.code}
                type="button"
                onClick={() => setLanguage(option.code)}
                className={`min-h-10 rounded-lg px-3 text-sm font-medium ${language === option.code ? "bg-primary-50 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300" : "text-surface-500 hover:bg-surface-50 dark:hover:bg-surface-800"}`}
              >
                {option.native}
              </button>
            ))}
          </div>
          <Link
            to={primaryLink}
            onClick={() => setMobileOpen(false)}
            className="mt-4 flex min-h-12 items-center justify-center gap-2 rounded-xl bg-primary-600 px-4 text-sm font-semibold text-white"
          >
            {status === "authenticated" ? t.openDashboard : t.startFreeTrial}
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      )}
    </header>
  );
}
