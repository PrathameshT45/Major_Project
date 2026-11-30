import { Moon, Sun } from "lucide-react";
import { useDarkMode } from "../../hooks/useDarkMode";
import { useLanguage } from "../../contexts/LanguageContext";
import { cn } from "../../lib/utils";

interface DarkModeToggleProps {
  className?: string;
  size?: "sm" | "md";
}

export function DarkModeToggle({ className, size = "md" }: DarkModeToggleProps) {
  const { isDark, toggle } = useDarkMode();
  const { t } = useLanguage();

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={t.toggleDarkMode}
      aria-pressed={isDark}
      className={cn(
        "flex items-center justify-center rounded-xl",
        "text-surface-500 hover:text-surface-800",
        "dark:text-surface-400 dark:hover:text-surface-100",
        "hover:bg-surface-100 dark:hover:bg-surface-800",
        "transition-all duration-200 focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-primary-500/35",
        size === "sm" ? "h-9 w-9" : "h-11 w-11",
        className
      )}
    >
      {isDark ? (
        <Sun className={size === "sm" ? "h-4 w-4" : "h-5 w-5"} />
      ) : (
        <Moon className={size === "sm" ? "h-4 w-4" : "h-5 w-5"} />
      )}
    </button>
  );
}
