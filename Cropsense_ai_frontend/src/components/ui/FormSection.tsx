import { useId, type ReactNode } from "react";
import { cn } from "../../lib/utils";

interface FormSectionProps {
  title: string;
  description?: string;
  step?: number;
  children: ReactNode;
  className?: string;
}

export function FormSection({
  title,
  description,
  step,
  children,
  className,
}: FormSectionProps) {
  const titleId = useId();
  return (
    <section
      aria-labelledby={titleId}
      className={cn(
        "rounded-2xl border border-surface-100 bg-white p-4 shadow-sm dark:border-surface-700 dark:bg-surface-800 sm:p-6",
        className,
      )}
    >
      <div className="mb-5 flex items-start gap-3">
        {step && (
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary-100 text-sm font-bold text-primary-700 dark:bg-primary-900/40 dark:text-primary-300">
            {step}
          </span>
        )}
        <div>
          <h2 id={titleId} className="text-base font-semibold text-surface-900 dark:text-surface-100 sm:text-lg">
            {title}
          </h2>
          {description && (
            <p className="mt-1 text-sm leading-relaxed text-surface-600 dark:text-surface-400">
              {description}
            </p>
          )}
        </div>
      </div>
      {children}
    </section>
  );
}
