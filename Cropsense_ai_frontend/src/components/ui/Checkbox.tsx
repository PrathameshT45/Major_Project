import { forwardRef, type InputHTMLAttributes, type ReactNode } from "react";
import { cn } from "../../lib/utils";

interface CheckboxProps extends InputHTMLAttributes<HTMLInputElement> {
  label: ReactNode;
  hasError?: boolean;
}

const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(
  ({ label, hasError, className, id, ...props }, ref) => {
    return (
      <label
        htmlFor={id}
        className={cn(
          "flex cursor-pointer items-start gap-3 select-none",
          "text-sm text-surface-700 dark:text-surface-300",
          className
        )}
      >
        <input
          ref={ref}
          id={id}
          type="checkbox"
          className={cn(
            "mt-0.5 h-5 w-5 shrink-0 cursor-pointer rounded-md border",
            "accent-primary-600 dark:accent-primary-500",
            hasError
              ? "border-danger-500"
              : "border-surface-300 dark:border-surface-600",
            "focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-primary-500/35",
            "transition-colors duration-150"
          )}
          aria-invalid={hasError ? "true" : undefined}
          {...props}
        />
        <span className="leading-snug">{label}</span>
      </label>
    );
  }
);

Checkbox.displayName = "Checkbox";
export { Checkbox };
