"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { SkillChip } from "@/components/shared/skill-chip";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getJob } from "@/features/jobs/services/job-service";
import { getRecommendation } from "@/features/recommendations/services/recommendation-service";
import { ROUTES } from "@/lib/routes";

export function MatchDetail({ jobId }: { jobId: string }) {
  const matchQuery = useQuery({
    queryKey: ["recommendation", jobId],
    queryFn: () => getRecommendation(jobId),
    retry: false,
  });

  const jobQuery = useQuery({
    queryKey: ["job", jobId],
    queryFn: () => getJob(jobId),
  });

  if (matchQuery.isLoading) {
    return <Skeleton className="h-72 w-full" />;
  }

  if (matchQuery.isError || !matchQuery.data) {
    return (
      <div className="space-y-4">
        <p className="text-sm text-destructive">
          Match not found. Recompute recommendations first.
        </p>
        <Button render={<Link href={ROUTES.recommendations} />}>
          Back to recommendations
        </Button>
      </div>
    );
  }

  const item = matchQuery.data;
  const title =
    jobQuery.data?.profile?.data.job_information?.title ||
    jobQuery.data?.title_hint ||
    "Recommended role";
  const company =
    jobQuery.data?.profile?.data.job_information?.company ||
    jobQuery.data?.company_hint;
  const explanation = item.explanation;

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-2">
          <p className="text-muted-foreground text-xs font-semibold tracking-wide uppercase">
            Rank {item.rank}
          </p>
          <h1 className="font-heading text-3xl font-semibold tracking-tight">
            {title}
          </h1>
          {company ? (
            <p className="text-muted-foreground text-sm">{company}</p>
          ) : null}
        </div>
        <div className="text-right">
          <p className="text-muted-foreground text-xs font-semibold uppercase">
            Match score
          </p>
          <p className="font-mono text-4xl font-semibold tabular-nums text-primary">
            {Math.round(item.match_score)}%
          </p>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card className="shadow-none">
          <CardHeader>
            <CardTitle className="text-base">Matched skills</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {item.matched_skills.length ? (
              item.matched_skills.map((skill) => (
                <SkillChip key={skill} label={skill} tone="matched" />
              ))
            ) : (
              <p className="text-muted-foreground text-sm">None listed.</p>
            )}
          </CardContent>
        </Card>
        <Card className="shadow-none">
          <CardHeader>
            <CardTitle className="text-base">Missing required skills</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {item.missing_required_skills.length ? (
              item.missing_required_skills.map((skill) => (
                <SkillChip key={skill} label={skill} tone="missing" />
              ))
            ) : (
              <p className="text-muted-foreground text-sm">No required gaps.</p>
            )}
          </CardContent>
        </Card>
      </div>

      <Card className="shadow-none">
        <CardHeader>
          <CardTitle className="text-lg">Why this match</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4 text-sm leading-relaxed">
          <p>{explanation?.summary ?? "Explanation not available yet."}</p>
          <InsightList title="Strengths" items={explanation?.strengths ?? []} />
          <InsightList title="Gaps" items={explanation?.gaps ?? []} />
          <InsightList
            title="Suggestions"
            items={explanation?.suggestions ?? []}
          />
        </CardContent>
      </Card>

      <div className="flex flex-wrap gap-2">
        <Button variant="outline" render={<Link href={ROUTES.recommendations} />}>
          Back to feed
        </Button>
        <Button variant="outline" render={<Link href={ROUTES.jobDetail(jobId)} />}>
          Open job
        </Button>
      </div>
    </div>
  );
}

function InsightList({ title, items }: { title: string; items: string[] }) {
  if (!items.length) return null;
  return (
    <div>
      <p className="mb-1 font-semibold">{title}</p>
      <ul className="list-disc space-y-1 pl-5">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
