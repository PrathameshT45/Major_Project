import { cn } from "../../lib/utils";

interface SpinnerProps {
  size?: "xs" | "sm" | "md" | "lg";
  className?: string;
  "aria-hidden"?: boolean;
  "aria-label"?: string;
}

const sizeMap = {
  xs: "h-3 w-3 border",
  sm: "h-4 w-4 border-2",
  md: "h-6 w-6 border-2",
  lg: "h-8 w-8 border-[3px]",
};

export function Spinner({
  size = "md",
  className,
  "aria-hidden": ariaHidden,
  "aria-label": ariaLabel,
}: SpinnerProps) {
  return (
    <span
      role={ariaHidden ? undefined : "status"}
      aria-label={ariaLabel ?? (ariaHidden ? undefined : "Loading")}
      aria-hidden={ariaHidden}
      className={cn(
        "inline-block animate-spin rounded-full",
        "border-current border-t-transparent",
        sizeMap[size],
        className
      )}
    />
  );
}
