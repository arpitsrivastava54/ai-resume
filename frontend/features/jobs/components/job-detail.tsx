"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect } from "react";
import { toast } from "sonner";

import { SkillChip } from "@/components/shared/skill-chip";
import { StatusBadge } from "@/components/shared/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getJob, reprocessJob } from "@/features/jobs/services/job-service";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";

export function JobDetail({ jobId }: { jobId: string }) {
  const queryClient = useQueryClient();
  const jobQuery = useQuery({
    queryKey: ["job", jobId],
    queryFn: () => getJob(jobId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "processing" || status === "pending" ? 2500 : false;
    },
  });

  useEffect(() => {
    if (jobQuery.data?.status === "ready") {
      void queryClient.invalidateQueries({ queryKey: ["jobs"] });
    }
  }, [jobQuery.data?.status, queryClient]);

  const reprocessMutation = useMutation({
    mutationFn: () => reprocessJob(jobId),
    onSuccess: () => {
      toast.success("Reprocessing started");
      void queryClient.invalidateQueries({ queryKey: ["job", jobId] });
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Reprocess failed");
    },
  });

  if (jobQuery.isLoading) {
    return <Skeleton className="h-64 w-full" />;
  }

  if (jobQuery.isError || !jobQuery.data) {
    return (
      <p className="text-destructive text-sm">
        Job not found or failed to load.
      </p>
    );
  }

  const job = jobQuery.data;
  const info = job.profile?.data.job_information;
  const reqs = job.profile?.data.professional_requirements;
  const title = info?.title || job.title_hint || "Untitled job";
  const company = info?.company || job.company_hint;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="font-heading text-3xl font-semibold tracking-tight">
              {title}
            </h1>
            <StatusBadge status={job.status} />
          </div>
          {company ? (
            <p className="text-muted-foreground text-sm">{company}</p>
          ) : null}
          {job.status === "processing" || job.status === "pending" ? (
            <p className="text-muted-foreground text-sm">
              Parsing and normalizing this job…
            </p>
          ) : null}
          {job.status === "failed" && job.error_message ? (
            <p className="text-destructive text-sm">{job.error_message}</p>
          ) : null}
        </div>
        <div className="flex flex-wrap gap-2">
          {job.status === "failed" ? (
            <Button
              variant="outline"
              onClick={() => reprocessMutation.mutate()}
              disabled={reprocessMutation.isPending}
            >
              Retry
            </Button>
          ) : null}
          {job.status === "ready" ? (
            <Button
              render={<Link href={ROUTES.recommendationDetail(job.id)} />}
            >
              View match
            </Button>
          ) : null}
          <Button variant="outline" render={<Link href={ROUTES.jobs} />}>
            Back to jobs
          </Button>
        </div>
      </div>

      {reqs ? (
        <Card className="shadow-none">
          <CardHeader>
            <CardTitle className="text-lg">Required skills</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {(reqs.required_skills ?? []).map((skill) => (
              <SkillChip key={skill} label={skill} />
            ))}
            {(reqs.preferred_skills ?? []).map((skill) => (
              <SkillChip key={`pref-${skill}`} label={skill} tone="default" />
            ))}
          </CardContent>
        </Card>
      ) : null}

      <Card className="shadow-none">
        <CardHeader>
          <CardTitle className="text-lg">Raw description</CardTitle>
        </CardHeader>
        <CardContent>
          <pre className="font-sans text-sm leading-relaxed whitespace-pre-wrap">
            {job.raw_description}
          </pre>
        </CardContent>
      </Card>
    </div>
  );
}
