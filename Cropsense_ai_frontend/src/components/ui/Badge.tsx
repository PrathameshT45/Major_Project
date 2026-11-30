import { type HTMLAttributes } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "../../lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium",
  {
    variants: {
      variant: {
        default:
          "bg-surface-100 text-surface-700 dark:bg-surface-700 dark:text-surface-200",
        primary:
          "bg-primary-100 text-primary-800 dark:bg-primary-900/40 dark:text-primary-300",
        success:
          "bg-primary-100 text-primary-800 dark:bg-primary-900/40 dark:text-primary-300",
        warning:
          "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300",
        danger:
          "bg-danger-50 text-danger-700 dark:bg-danger-900/40 dark:text-danger-300",
        info: "bg-blue-50 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300",
      },
    },
    defaultVariants: { variant: "default" },
  }
);

export interface BadgeProps
  extends HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ variant, className, children, ...props }: BadgeProps) {
  return (
    <span className={cn(badgeVariants({ variant }), className)} {...props}>
      {children}
    </span>
  );
}
