import { Sparkles, type LucideIcon } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";

export function EmptyState({
  icon: Icon = Sparkles,
  title,
  description,
  action,
}: {
  icon?: LucideIcon;
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <Card className="cm-card border-dashed border-slate-200">
      <CardContent className="flex flex-col items-center justify-center gap-3 py-14 text-center">
        <div className="flex size-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-600">
          <Icon className="size-6" aria-hidden />
        </div>
        <h3 className="text-lg font-bold text-slate-900">{title}</h3>
        <p className="max-w-md text-sm text-slate-500">{description}</p>
        {action ? <div className="pt-2">{action}</div> : null}
      </CardContent>
    </Card>
  );
}
