import type { Metadata } from "next";
import { Suspense } from "react";

import { Skeleton } from "@/components/ui/skeleton";
import { MatchDetail } from "@/features/recommendations/components/match-detail";

export const metadata: Metadata = { title: "Match detail" };

export default function MatchDetailPage({
  params,
}: {
  params: Promise<{ jobId: string }>;
}) {
  return (
    <Suspense fallback={<Skeleton className="h-72 w-full" />}>
      <MatchDetailLoader params={params} />
    </Suspense>
  );
}

async function MatchDetailLoader({
  params,
}: {
  params: Promise<{ jobId: string }>;
}) {
  const { jobId } = await params;
  return <MatchDetail jobId={jobId} />;
}
