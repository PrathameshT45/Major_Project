import { cn } from "../../lib/utils";

interface SkeletonProps {
  className?: string;
  /** Render as a circle (for avatars) */
  circle?: boolean;
}

export function Skeleton({ className, circle }: SkeletonProps) {
  return (
    <div
      aria-hidden="true"
      className={cn(
        "animate-pulse bg-surface-200 dark:bg-surface-700",
        circle ? "rounded-full" : "rounded-lg",
        className
      )}
    />
  );
}

/** Convenience wrapper for a text-line skeleton */
export function SkeletonText({
  lines = 1,
  className,
}: {
  lines?: number;
  className?: string;
}) {
  return (
    <div className={cn("flex flex-col gap-2", className)}>
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton
          key={i}
          className={cn("h-4", i === lines - 1 && lines > 1 ? "w-3/4" : "w-full")}
        />
      ))}
    </div>
  );
}
