"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { EmptyState } from "@/components/shared/empty-state";
import { SkillChip } from "@/components/shared/skill-chip";
import { StatusBadge } from "@/components/shared/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { listMyJobs } from "@/features/jobs/services/job-service";
import { ROUTES } from "@/lib/routes";

export function JobsList() {
  const jobsQuery = useQuery({
    queryKey: ["jobs"],
    queryFn: listMyJobs,
  });

  if (jobsQuery.isLoading) {
    return (
      <div className="space-y-3">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-24 w-full" />
      </div>
    );
  }

  const items = jobsQuery.data?.items ?? [];

  return (
    <div className="flex flex-col gap-6 pt-1">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Jobs
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Job descriptions you’ve pasted for matching.
          </p>
        </div>
        <Button className="rounded-xl" render={<Link href={ROUTES.jobNew} />}>
          Paste job description
        </Button>
      </div>

      {!items.length ? (
        <EmptyState
          title="No jobs yet"
          description="Paste a job description to start building your match feed."
          action={
            <Button render={<Link href={ROUTES.jobNew} />}>
              Paste job description
            </Button>
          }
        />
      ) : (
        <div className="flex flex-col gap-3">
          {items.map((job) => {
            const title =
              job.profile?.data.job_information?.title ||
              job.title_hint ||
              "Untitled job";
            const company =
              job.profile?.data.job_information?.company ||
              job.company_hint ||
              null;
            const skills =
              job.profile?.data.professional_requirements?.required_skills?.slice(
                0,
                5,
              ) ?? [];

            return (
              <Card key={job.id} className="shadow-none">
                <CardContent className="flex flex-col gap-3 py-5 sm:flex-row sm:items-center sm:justify-between">
                  <div className="space-y-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <Link
                        href={ROUTES.jobDetail(job.id)}
                        className="font-heading text-lg font-semibold hover:underline"
                      >
                        {title}
                      </Link>
                      <StatusBadge status={job.status} />
                    </div>
                    {company ? (
                      <p className="text-muted-foreground text-sm">{company}</p>
                    ) : null}
                    <div className="flex flex-wrap gap-2">
                      {skills.map((skill) => (
                        <SkillChip key={skill} label={skill} />
                      ))}
                    </div>
                  </div>
                  <Button
                    variant="outline"
                    render={<Link href={ROUTES.jobDetail(job.id)} />}
                  >
                    View
                  </Button>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
