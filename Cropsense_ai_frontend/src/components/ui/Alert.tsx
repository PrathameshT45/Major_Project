import { type ReactNode } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { X, Info, CheckCircle2, AlertTriangle, XCircle } from "lucide-react";
import { cn } from "../../lib/utils";
import { useLanguage } from "../../contexts/LanguageContext";

const alertVariants = cva(
  "relative flex items-start gap-3 rounded-xl border p-4 text-sm",
  {
    variants: {
      variant: {
        info: "border-info-500/30 bg-info-50/60 text-info-700 dark:bg-info-900/20 dark:text-info-300",
        success:
          "border-primary-200 bg-primary-50 text-primary-800 dark:bg-primary-900/20 dark:text-primary-300",
        warning:
          "border-amber-200 bg-amber-50 text-amber-800 dark:bg-amber-900/20 dark:text-amber-300",
        danger:
          "border-danger-200 bg-danger-50 text-danger-800 dark:bg-danger-900/20 dark:text-danger-300",
      },
    },
    defaultVariants: { variant: "info" },
  }
);

const iconMap = {
  info: Info,
  success: CheckCircle2,
  warning: AlertTriangle,
  danger: XCircle,
};

export interface AlertProps extends VariantProps<typeof alertVariants> {
  title?: string;
  children: ReactNode;
  onDismiss?: () => void;
  className?: string;
}

export function Alert({
  variant = "info",
  title,
  children,
  onDismiss,
  className,
}: AlertProps) {
  const Icon = iconMap[variant ?? "info"];
  const { t } = useLanguage();

  return (
    <div
      role="alert"
      aria-live="polite"
      className={cn(alertVariants({ variant }), className)}
    >
      <Icon className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
      <div className="flex-1 min-w-0">
        {title && <p className="font-semibold leading-snug">{title}</p>}
        <div className={cn("leading-relaxed", title && "mt-0.5")}>{children}</div>
      </div>
      {onDismiss && (
        <button
          type="button"
          onClick={onDismiss}
          aria-label={t.dismiss}
          className="ml-auto -mr-1 -mt-1 rounded-lg p-1.5 opacity-60 hover:opacity-100 transition-opacity"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      )}
    </div>
  );
}
