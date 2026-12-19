import type { Metadata } from "next";
import { Suspense } from "react";

import { Skeleton } from "@/components/ui/skeleton";
import { JobDetail } from "@/features/jobs/components/job-detail";

export const metadata: Metadata = { title: "Job detail" };

export default function JobDetailPage({
  params,
}: {
  params: Promise<{ jobId: string }>;
}) {
  return (
    <Suspense fallback={<Skeleton className="h-64 w-full" />}>
      <JobDetailLoader params={params} />
    </Suspense>
  );
}

async function JobDetailLoader({
  params,
}: {
  params: Promise<{ jobId: string }>;
}) {
  const { jobId } = await params;
  return <JobDetail jobId={jobId} />;
}
