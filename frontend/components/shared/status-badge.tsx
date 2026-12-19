import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

const TONE: Record<string, string> = {
  ready: "border-emerald-200 bg-emerald-50 text-emerald-700",
  processing: "border-amber-200 bg-amber-50 text-amber-800",
  uploaded: "border-blue-200 bg-blue-50 text-blue-700",
  pending: "border-slate-200 bg-slate-100 text-slate-700",
  failed: "border-rose-200 bg-rose-50 text-rose-700",
};

const LABEL: Record<string, string> = {
  ready: "Ready",
  processing: "Processing",
  uploaded: "Uploaded",
  pending: "Pending",
  failed: "Failed",
};

export function StatusBadge({
  status,
  className,
}: {
  status: string;
  className?: string;
}) {
  return (
    <Badge
      variant="outline"
      className={cn(
        "rounded-full px-2.5 py-0.5 text-xs font-semibold",
        TONE[status] ?? TONE.pending,
        className,
      )}
    >
      {LABEL[status] ?? status}
    </Badge>
  );
}
