import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "../../lib/utils";
import { Spinner } from "./Spinner";

const buttonVariants = cva(
  // Base — shared across all variants
  [
    "inline-flex items-center justify-center gap-2",
    "rounded-xl font-semibold text-sm",
    "min-h-[44px] px-5",           // WCAG 44px touch target
    "transition-all duration-200 ease-out",
    "focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-primary-500/40",
    "disabled:pointer-events-none disabled:opacity-50",
    "select-none",
    "@media (prefers-reduced-motion: reduce) { transition: none }",
  ],
  {
    variants: {
      variant: {
        primary: [
          "bg-primary-600 text-white shadow-[0_2px_8px_rgb(22_163_74/0.25)]",
          "hover:bg-primary-700 hover:shadow-[0_4px_16px_rgb(22_163_74/0.30)] hover:-translate-y-0.5",
          "active:translate-y-0 active:shadow-sm",
        ],
        secondary: [
          "bg-white text-surface-700 border border-surface-200 shadow-sm",
          "hover:bg-surface-50 hover:border-surface-300 hover:-translate-y-0.5",
          "active:translate-y-0",
          "dark:bg-surface-800 dark:text-surface-200 dark:border-surface-700",
          "dark:hover:bg-surface-700",
        ],
        ghost: [
          "text-surface-600 bg-transparent",
          "hover:bg-surface-100 hover:text-surface-900",
          "dark:text-surface-400 dark:hover:bg-surface-800 dark:hover:text-surface-100",
        ],
        danger: [
          "bg-danger-600 text-white shadow-sm",
          "hover:bg-danger-500 hover:-translate-y-0.5",
          "active:translate-y-0",
        ],
        link: [
          "text-primary-600 underline-offset-4 hover:underline min-h-0 px-0",
          "dark:text-primary-400",
        ],
      },
      size: {
        sm: "text-xs min-h-[36px] px-3 rounded-lg",
        md: "text-sm min-h-[44px] px-5",
        lg: "text-base min-h-[52px] px-7",
        icon: "min-h-[44px] w-[44px] px-0 rounded-xl",
      },
      fullWidth: {
        true: "w-full",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  }
);

export interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  loading?: boolean;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      className,
      variant,
      size,
      fullWidth,
      loading = false,
      disabled,
      leftIcon,
      rightIcon,
      children,
      ...props
    },
    ref
  ) => {
    return (
      <button
        ref={ref}
        disabled={disabled || loading}
        aria-disabled={disabled || loading}
        aria-busy={loading}
        className={cn(buttonVariants({ variant, size, fullWidth, className }))}
        {...props}
      >
        {loading ? (
          <Spinner size="sm" aria-hidden={true} />
        ) : (
          leftIcon && <span aria-hidden="true">{leftIcon}</span>
        )}
        {children}
        {!loading && rightIcon && <span aria-hidden="true">{rightIcon}</span>}
      </button>
    );
  }
);

Button.displayName = "Button";
export { Button, buttonVariants };
