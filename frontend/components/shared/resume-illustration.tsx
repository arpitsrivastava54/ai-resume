import { Check } from "lucide-react";

import { cn } from "@/lib/utils";

export function ResumeCardIllustration({
  showLabel = true,
  className,
}: {
  showLabel?: boolean;
  className?: string;
}) {
  return (
    <div className={cn("relative inline-flex items-center justify-center", className)}>
      <div className="relative h-24 w-28 rotate-3 rounded-xl border border-blue-100 bg-white/95 p-3 shadow-sm">
        {showLabel ? (
          <p className="mb-1.5 text-[9px] font-bold tracking-tight text-slate-700">
            Resume
          </p>
        ) : null}
        <div className="flex items-start gap-2">
          <div className="flex size-6 shrink-0 items-center justify-center rounded-md bg-blue-100/80">
            <div className="size-3 rounded-full bg-blue-400/70" />
          </div>
          <div className="flex-1 space-y-1.5 pt-0.5">
            <div className="h-1.5 w-full rounded-full bg-blue-200/80" />
            <div className="h-1.5 w-3/4 rounded-full bg-slate-200" />
          </div>
        </div>
        <div className="mt-2.5 space-y-1.5">
          <div className="h-1.5 w-full rounded-full bg-slate-100" />
          <div className="h-1.5 w-5/6 rounded-full bg-slate-100" />
          <div className="h-1.5 w-2/3 rounded-full bg-slate-100" />
        </div>
      </div>
      <span className="absolute -right-2 -bottom-1.5 flex size-7 items-center justify-center rounded-full bg-emerald-500 text-white shadow-md ring-2 ring-white">
        <Check className="size-4 stroke-[2.5]" />
      </span>
    </div>
  );
}
