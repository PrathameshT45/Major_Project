import { forwardRef, type InputHTMLAttributes, type ReactNode } from "react";
import { cn } from "../../lib/utils";

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  hasError?: boolean;
  leftAdornment?: ReactNode;
  rightAdornment?: ReactNode;
}

const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, hasError, leftAdornment, rightAdornment, ...props }, ref) => {
    return (
      <div className="relative flex items-center">
        {leftAdornment && (
          <span
            className="pointer-events-none absolute left-3 flex items-center text-surface-400"
            aria-hidden="true"
          >
            {leftAdornment}
          </span>
        )}
        <input
          ref={ref}
          className={cn(
            // Layout
            "w-full rounded-xl border bg-white px-4 py-3",
            "text-sm text-surface-900 placeholder:text-surface-400",
            // Dark mode
            "dark:bg-surface-800 dark:text-surface-100 dark:placeholder:text-surface-500",
            // Border
            hasError
              ? "border-danger-500 focus:border-danger-500 dark:border-danger-500"
              : "border-surface-200 focus:border-primary-500 dark:border-surface-700 dark:focus:border-primary-400",
            // Focus
            "outline-none focus-visible:ring-[3px]",
            hasError
              ? "focus-visible:ring-danger-500/25"
              : "focus-visible:ring-primary-500/30",
            // Transitions
            "transition-colors duration-150",
            // Adornment padding
            leftAdornment && "pl-10",
            rightAdornment && "pr-10",
            // Minimum touch target height
            "min-h-[44px]",
            className
          )}
          aria-invalid={hasError ? "true" : undefined}
          {...props}
        />
        {rightAdornment && (
          <span className="absolute right-3 flex items-center">
            {rightAdornment}
          </span>
        )}
      </div>
    );
  }
);

Input.displayName = "Input";
export { Input };
