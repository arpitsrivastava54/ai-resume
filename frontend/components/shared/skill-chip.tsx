import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

type SkillChipProps = {
  label: string;
  tone?: "default" | "matched" | "missing" | "blue";
  className?: string;
};

export function SkillChip({
  label,
  tone = "default",
  className,
}: SkillChipProps) {
  return (
    <Badge
      variant="outline"
      className={cn(
        "h-auto rounded-lg px-2.5 py-1 text-xs font-medium",
        tone === "matched" &&
          "border-emerald-200 bg-emerald-50 text-emerald-700",
        tone === "missing" && "border-amber-200 bg-amber-50 text-amber-800",
        tone === "blue" && "border-blue-100 bg-blue-50/80 text-slate-700",
        tone === "default" &&
          "border-slate-200 bg-slate-100/80 text-slate-700",
        className,
      )}
    >
      {label}
    </Badge>
  );
}
