import { Menu, Sprout, Globe, LogOut } from "lucide-react";
import { DarkModeToggle } from "./ui/DarkModeToggle";
import { useAuth } from "../contexts/AuthContext";
import { useNavigate } from "react-router-dom";
import { useLanguage, type Language } from "../contexts/LanguageContext";
import { Link } from "react-router-dom";
import { useState, useRef, useEffect } from "react";

interface NavbarProps {
  onMenuToggle?: () => void;
  showMenu?: boolean;
}

const LANGUAGE_OPTIONS: { code: Language; label: string; native: string }[] = [
  { code: "en", label: "English", native: "English" },
  { code: "kn", label: "Kannada", native: "ಕನ್ನಡ" },
  { code: "mr", label: "Marathi", native: "मराठी" },
  { code: "hi", label: "Hindi", native: "हिंदी" },
];

export default function Navbar({ onMenuToggle, showMenu = true }: NavbarProps) {
  const { language, setLanguage, t } = useLanguage();
  const { user, signOut, status } = useAuth();
  const navigate = useNavigate();
  const [langOpen, setLangOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);
  const userDropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown on outside click
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setLangOpen(false);
      }
    }
    if (langOpen) document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, [langOpen]);

  // Close user dropdown on outside click
  useEffect(() => {
    function handleUserClick(e: MouseEvent) {
      if (
        userDropdownRef.current &&
        !userDropdownRef.current.contains(e.target as Node)
      ) {
        setUserOpen(false);
      }
    }
    if (userOpen) document.addEventListener("mousedown", handleUserClick);
    return () => document.removeEventListener("mousedown", handleUserClick);
  }, [userOpen]);

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setLangOpen(false);
        setUserOpen(false);
      }
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, []);

  async function handleSignOut() {
    setUserOpen(false);
    await signOut();
    navigate("/sign-in");
  }

  const currentLang = LANGUAGE_OPTIONS.find((l) => l.code === language);

  return (
    <header className="sticky top-0 z-40 w-full border-b border-surface-200 dark:border-surface-800 bg-white/80 dark:bg-surface-900/80 backdrop-blur-md">
      <div className="flex h-16 items-center justify-between px-4 md:px-6">
        {/* Left */}
        <div className="flex items-center gap-3">
          {showMenu && (
            <button
              type="button"
              onClick={onMenuToggle}
              className="rounded-lg p-2 text-surface-600 hover:bg-surface-100 focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-primary-500/40 dark:text-surface-300 dark:hover:bg-surface-800 lg:hidden"
              aria-label={t.navOpenMenu}
              aria-haspopup="dialog"
            >
              <Menu className="h-5 w-5" />
            </button>
          )}
          <Link to="/" className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-white">
              <Sprout className="h-5 w-5" />
            </div>
            <span className="text-base font-semibold text-surface-900 dark:text-surface-100 sm:text-lg">
              {t.appName}
            </span>
          </Link>
        </div>

        {/* Right */}
        <div className="flex items-center gap-2">
          {/* Language Selector Dropdown */}
          <div className="relative" ref={dropdownRef}>
            <button
              type="button"
              onClick={() => setLangOpen((v) => !v)}
              className="flex min-h-[44px] items-center gap-1.5 rounded-lg border border-surface-200 px-2.5 text-sm font-medium text-surface-700 transition-colors hover:bg-surface-100 focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-primary-500/40 dark:border-surface-700 dark:text-surface-200 dark:hover:bg-surface-800 sm:px-3"
              aria-label={t.navLanguage}
              aria-haspopup="listbox"
              aria-expanded={langOpen}
            >
              <Globe className="h-4 w-4 text-surface-500" />
              <span className="hidden sm:inline">{currentLang?.native ?? "English"}</span>
              <svg className="h-3 w-3 text-surface-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </button>
            {langOpen && (
              <div
                className="absolute right-0 mt-1.5 w-44 rounded-xl border border-surface-100 bg-white py-1.5 shadow-lg dark:border-surface-700 dark:bg-surface-800"
                role="listbox"
              >
                {LANGUAGE_OPTIONS.map((opt) => (
                  <button
                    key={opt.code}
                    role="option"
                    aria-selected={language === opt.code}
                    onClick={() => {
                      setLanguage(opt.code);
                      setLangOpen(false);
                    }}
                    className={`w-full px-4 py-2 text-left text-sm transition-colors hover:bg-surface-50 dark:hover:bg-surface-700 ${
                      language === opt.code
                        ? "font-semibold text-primary-600 dark:text-primary-300"
                        : "text-surface-700 dark:text-surface-200"
                    }`}
                  >
                    <span className="block">{opt.native}</span>
                    <span className="block text-xs text-surface-400">{opt.label}</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Dark Mode Toggle */}
          <DarkModeToggle size="sm" />

          {/* Profile / Sign Out */}
          {status === "authenticated" && user && (
            <div className="relative" ref={userDropdownRef}>
              <button
                type="button"
                onClick={() => setUserOpen((v) => !v)}
                aria-haspopup="menu"
                aria-expanded={userOpen}
                aria-label={t.profile}
                className="flex h-9 w-9 items-center justify-center rounded-full bg-primary-600 text-white text-sm font-semibold hover:bg-primary-700 transition-colors focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-primary-500/35"
              >
                {user.name.charAt(0).toUpperCase()}
              </button>
              {userOpen && (
                <div
                  role="menu"
                  className="absolute right-0 mt-1.5 w-52 rounded-xl border border-surface-100 dark:border-surface-700 bg-white dark:bg-surface-800 py-1.5 shadow-lg z-50"
                >
                  <div className="px-4 py-2 border-b border-surface-100 dark:border-surface-700">
                    <p className="text-sm font-semibold text-surface-900 dark:text-surface-100 truncate">{user.name}</p>
                    <p className="text-xs text-surface-400 truncate">{user.email}</p>
                  </div>
                  <button
                    role="menuitem"
                    onClick={handleSignOut}
                    className="flex w-full items-center gap-2 px-4 py-2.5 text-sm text-danger-600 dark:text-danger-400 hover:bg-danger-50 dark:hover:bg-danger-900/20 transition-colors"
                  >
                    <LogOut className="h-4 w-4" />
                    {t.navSignOut}
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
