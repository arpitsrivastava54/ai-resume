import Link from "next/link";
import { Compass } from "lucide-react";

import { ROUTES } from "@/lib/routes";
import { cn } from "@/lib/utils";

type BrandMarkProps = {
  href?: string;
  className?: string;
  size?: "sm" | "md";
};

export function BrandMark({
  href = ROUTES.home,
  className,
  size = "md",
}: BrandMarkProps) {
  const iconBox = size === "sm" ? "size-8" : "size-9";
  const title = size === "sm" ? "text-[17px]" : "text-xl";

  return (
    <Link
      href={href}
      className={cn(
        "inline-flex items-center gap-2.5 text-foreground rounded-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
        className,
      )}
    >
      <span
        className={cn(
          "inline-flex items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 text-white shadow-sm shadow-blue-600/20",
          iconBox,
        )}
      >
        <Compass className="size-4.5" aria-hidden />
      </span>
      <span className={cn("font-bold tracking-tight text-slate-900", title)}>
        CareerMatch <span className="text-primary">AI</span>
      </span>
    </Link>
  );
}
