import { cn } from "@/lib/utils";

export function ScoreRing({
  score,
  max = 100,
  label,
  size = "md",
  showOutOf = false,
  className,
}: {
  score: number;
  max?: number;
  label?: string;
  size?: "sm" | "md" | "lg";
  showOutOf?: boolean;
  className?: string;
}) {
  const pct = Math.max(0, Math.min(100, (score / max) * 100));
  const dims = size === "sm" ? 84 : size === "lg" ? 156 : 124;
  const strokeWidth = size === "sm" ? 8 : size === "lg" ? 12 : 10;
  const radius = dims / 2 - strokeWidth - 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (pct / 100) * circumference;

  const ringColor =
    pct >= 75
      ? "text-emerald-500"
      : pct >= 55
        ? "text-blue-600"
        : "text-amber-500";

  return (
    <div className={cn("relative inline-flex flex-col items-center", className)}>
      <svg
        width={dims}
        height={dims}
        viewBox={`0 0 ${dims} ${dims}`}
        aria-hidden
      >
        <circle
          cx={dims / 2}
          cy={dims / 2}
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeWidth={strokeWidth}
          className="text-slate-100"
        />
        <circle
          cx={dims / 2}
          cy={dims / 2}
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className={cn(
            "transition-[stroke-dashoffset] duration-500",
            ringColor,
          )}
          transform={`rotate(-90 ${dims / 2} ${dims / 2})`}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <div className="flex items-baseline gap-0.5">
          <span
            className={cn(
              "font-bold tabular-nums text-slate-900",
              size === "sm"
                ? "text-lg"
                : size === "lg"
                  ? "text-4xl"
                  : "text-2xl",
            )}
          >
            {Math.round(score)}
          </span>
          {showOutOf ? (
            <span className="text-xs font-medium text-slate-400">
              /{max}
            </span>
          ) : (
            <span
              className={cn(
                "font-bold text-slate-900",
                size === "sm" ? "text-xs" : "text-sm",
              )}
            >
              %
            </span>
          )}
        </div>
        {label ? (
          <span className="mt-0.5 text-[11px] font-medium text-slate-500">
            {label}
          </span>
        ) : null}
      </div>
    </div>
  );
}
