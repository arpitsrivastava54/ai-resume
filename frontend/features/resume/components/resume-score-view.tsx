"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  AlertCircle,
  ArrowRight,
  BriefcaseBusiness,
  CheckCircle2,
  Code2,
  Eye,
  FileCheck2,
  FileText,
  Info,
  Layers,
  RefreshCw,
  Rocket,
  Sparkles,
  Target,
  ThumbsUp,
} from "lucide-react";
import { toast } from "sonner";

import { EmptyState } from "@/components/shared/empty-state";
import { ResumeCardIllustration } from "@/components/shared/resume-illustration";
import { ScoreRing } from "@/components/shared/score-ring";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import {
  getResumeScore,
  listResumes,
  recomputeResumeScore,
} from "@/features/resume/services/resume-service";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";

function formatDate(iso?: string | null) {
  if (!iso) return "Recently";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "Recently";
  return d.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function getScoreBadge(score: number) {
  if (score >= 80) return "Strong Resume";
  if (score >= 65) return "Good Resume";
  return "Needs Polish";
}

function getDimensionIcon(idx: number) {
  const icons = [Layers, FileText, Code2, BriefcaseBusiness, FileCheck2];
  return icons[idx % icons.length];
}

export function ResumeScoreView() {
  const queryClient = useQueryClient();

  const resumesQuery = useQuery({
    queryKey: ["resumes"],
    queryFn: listResumes,
  });

  const scoreQuery = useQuery({
    queryKey: ["resume-score"],
    queryFn: getResumeScore,
    retry: false,
  });

  const recomputeMutation = useMutation({
    mutationFn: recomputeResumeScore,
    onSuccess: () => {
      toast.success("Resume score recomputed");
      void queryClient.invalidateQueries({ queryKey: ["resume-score"] });
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Recompute failed");
    },
  });

  const activeResume =
    resumesQuery.data?.items.find((r) => r.is_active) ??
    resumesQuery.data?.items[0] ??
    null;

  if (scoreQuery.isLoading) {
    return (
      <div className="space-y-5 pt-2">
        <Skeleton className="h-10 w-72" />
        <div className="grid gap-5 lg:grid-cols-2">
          <Skeleton className="h-32 rounded-2xl" />
          <Skeleton className="h-32 rounded-2xl" />
        </div>
        <div className="grid gap-5 lg:grid-cols-2">
          <Skeleton className="h-56 rounded-2xl" />
          <Skeleton className="h-56 rounded-2xl" />
        </div>
      </div>
    );
  }

  if (scoreQuery.isError || !scoreQuery.data) {
    return (
      <EmptyState
        icon={FileCheck2}
        title="Resume score not available"
        description="Process a resume first, then compute your AI resume quality score and ATS breakdown."
        action={
          <div className="flex flex-wrap justify-center gap-2">
            <Button className="rounded-xl" render={<Link href={ROUTES.resumeUpload} />}>
              Upload resume
            </Button>
            <Button
              variant="outline"
              className="rounded-xl"
              onClick={() => recomputeMutation.mutate()}
              disabled={recomputeMutation.isPending}
            >
              Compute score
            </Button>
          </div>
        }
      />
    );
  }

  const score = scoreQuery.data;
  const overall = Math.round(score.overall_score);
  const dimensions = Object.values(score.breakdown ?? {});
  const potentialGain = Math.max(4, Math.min(20, 100 - overall));

  return (
    <div className="flex flex-col gap-5 pt-1">
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Resume Score & Analysis
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            AI-powered evaluation of your resume for ATS, completeness, and job
            readiness.
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          className="rounded-xl border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
          onClick={() => recomputeMutation.mutate()}
          disabled={recomputeMutation.isPending}
        >
          <RefreshCw
            className={`mr-1.5 size-3.5 ${recomputeMutation.isPending ? "animate-spin" : ""}`}
          />
          {recomputeMutation.isPending ? "Analyzing..." : "Recompute Score"}
        </Button>
      </div>

      {/* Top Row: File Info + AI Analysis Complete */}
      <div className="grid gap-5 lg:grid-cols-12">
        <Card className="cm-card lg:col-span-6">
          <CardContent className="flex flex-col items-start gap-5 p-5 sm:flex-row sm:items-center">
            <ResumeCardIllustration showLabel={false} className="shrink-0" />
            <div className="min-w-0 flex-1 space-y-2.5">
              <div>
                <p className="truncate text-base font-bold text-slate-900">
                  {activeResume?.media.original_filename ?? "Active_Resume.pdf"}
                </p>
                <p className="text-xs text-slate-500">
                  {activeResume
                    ? `${(activeResume.media.file_size_bytes / 1024 / 1024).toFixed(2)} MB · Updated: ${formatDate(activeResume.updated_at)}`
                    : `Updated: ${formatDate(score.updated_at)}`}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                {activeResume?.media.public_url ? (
                  <Button
                    variant="outline"
                    size="sm"
                    className="rounded-xl border-slate-200 bg-white text-xs font-semibold"
                    render={
                      <a
                        href={activeResume.media.public_url}
                        target="_blank"
                        rel="noreferrer"
                      />
                    }
                  >
                    <Eye className="mr-1.5 size-3.5" />
                    View Resume
                  </Button>
                ) : null}
                <Button
                  variant="outline"
                  size="sm"
                  className="rounded-xl border-slate-200 bg-white text-xs font-semibold"
                  render={<Link href={ROUTES.resumeUpload} />}
                >
                  <RefreshCw className="mr-1.5 size-3.5" />
                  Replace Resume
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="cm-card cm-hero-gradient border-blue-100/80 lg:col-span-6">
          <CardContent className="flex h-full items-center justify-between gap-4 p-6">
            <div className="space-y-1.5">
              <div className="flex items-center gap-2 text-lg font-bold text-slate-900">
                <Sparkles className="size-5 text-blue-600" />
                AI Analysis Complete
              </div>
              <p className="max-w-md text-sm text-slate-600">
                Your resume has been analyzed for ATS compatibility, content
                quality, and overall job readiness.
              </p>
            </div>
            <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-emerald-500 text-white shadow-sm">
              <CheckCircle2 className="size-5" />
            </span>
          </CardContent>
        </Card>
      </div>

      {/* Middle Row: Overall Resume Score + Score Breakdown */}
      <div className="grid gap-5 lg:grid-cols-12">
        <Card className="cm-card cm-mint-card lg:col-span-5">
          <CardContent className="flex h-full flex-col items-center gap-5 p-6 sm:flex-row">
            <div className="flex shrink-0 flex-col items-center">
              <ScoreRing score={overall} showOutOf size="lg" />
              <Badge className="-mt-3 rounded-full border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700 shadow-xs hover:bg-emerald-50">
                {getScoreBadge(overall)}
              </Badge>
            </div>

            <div className="space-y-3 text-center sm:text-left">
              <h2 className="text-lg font-bold text-slate-900">
                Overall Resume Score
              </h2>
              <p className="text-sm leading-relaxed text-slate-600">
                {score.explanation ??
                  "Your resume is well-structured, relevant, and ATS-friendly. A few improvements can make it even stronger."}
              </p>
              <div className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500">
                <Info className="size-3.5 text-slate-400" />
                <span>
                  +{potentialGain} points possible with suggested improvements.
                </span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="cm-card lg:col-span-7">
          <CardContent className="p-6">
            <h2 className="mb-4 text-base font-bold text-slate-900">
              Score Breakdown
            </h2>
            <div className="space-y-3.5">
              {dimensions.map((dim, idx) => {
                const Icon = getDimensionIcon(idx);
                const val = Math.round(dim.score);
                return (
                  <div
                    key={dim.name}
                    className="grid grid-cols-12 items-center gap-3"
                  >
                    <div className="col-span-5 flex items-center gap-2.5 sm:col-span-5">
                      <span className="flex size-7 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                        <Icon className="size-3.5" />
                      </span>
                      <span className="truncate text-sm font-medium capitalize text-slate-800">
                        {dim.name.replaceAll("_", " ")}
                      </span>
                    </div>
                    <div className="col-span-5 sm:col-span-5">
                      <Progress
                        value={val}
                        className="h-2.5 bg-slate-100"
                        indicatorClassName="bg-emerald-500"
                      />
                    </div>
                    <div className="col-span-2 text-right text-sm font-bold tabular-nums text-slate-900">
                      {val}
                      <span className="text-xs font-normal text-slate-400">
                        /100
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Bottom 3 Columns: Strengths | Areas to Improve | AI Recommendations */}
      <div className="grid gap-5 md:grid-cols-3">
        {/* Strengths */}
        <Card className="cm-card cm-mint-card">
          <CardContent className="p-5">
            <div className="mb-3.5 flex items-center gap-2">
              <ThumbsUp className="size-5 text-emerald-600" />
              <h3 className="text-base font-bold text-slate-900">Strengths</h3>
            </div>
            {score.strengths?.length ? (
              <ul className="divide-y divide-emerald-100/70">
                {score.strengths.map((item) => (
                  <li
                    key={item}
                    className="flex items-start gap-2.5 py-2.5 text-sm text-slate-700 first:pt-0 last:pb-0"
                  >
                    <CheckCircle2 className="mt-0.5 size-4 shrink-0 text-emerald-500" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-500">No strengths listed.</p>
            )}
          </CardContent>
        </Card>

        {/* Areas to Improve */}
        <Card className="cm-card cm-rose-card">
          <CardContent className="p-5">
            <div className="mb-3.5 flex items-center gap-2">
              <Target className="size-5 text-rose-500" />
              <h3 className="text-base font-bold text-slate-900">
                Areas to Improve
              </h3>
            </div>
            {score.weaknesses?.length ? (
              <ul className="divide-y divide-rose-100/70">
                {score.weaknesses.map((item) => (
                  <li
                    key={item}
                    className="flex items-start gap-2.5 py-2.5 text-sm text-slate-700 first:pt-0 last:pb-0"
                  >
                    <AlertCircle className="mt-0.5 size-4 shrink-0 text-rose-500" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-500">
                No major weaknesses detected.
              </p>
            )}
          </CardContent>
        </Card>

        {/* AI Recommendations */}
        <Card className="cm-card cm-blue-card">
          <CardContent className="p-5">
            <div className="mb-3.5 flex items-center gap-2">
              <Sparkles className="size-5 text-blue-600" />
              <h3 className="text-base font-bold text-slate-900">
                AI Recommendations
              </h3>
            </div>
            {score.suggestions?.length ? (
              <ul className="divide-y divide-blue-100/70">
                {score.suggestions.map((item, idx) => (
                  <li
                    key={item}
                    className="flex items-start gap-3 py-2.5 text-sm text-slate-700 first:pt-0 last:pb-0"
                  >
                    <span className="mt-0.5 flex size-5 shrink-0 items-center justify-center rounded-full bg-blue-100 text-xs font-bold text-blue-700">
                      {idx + 1}
                    </span>
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-500">
                No additional recommendations.
              </p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Bottom CTA Banner */}
      <Card className="cm-card cm-hero-gradient border-blue-100/80">
        <CardContent className="flex flex-col items-start justify-between gap-4 p-5 sm:flex-row sm:items-center">
          <div className="flex items-center gap-4">
            <span className="flex size-11 shrink-0 items-center justify-center rounded-2xl bg-blue-100 text-blue-600">
              <Rocket className="size-5" />
            </span>
            <div>
              <h3 className="text-base font-bold text-slate-900">
                Make Your Resume Job-Ready
              </h3>
              <p className="text-sm text-slate-600">
                Follow the above suggestions to improve your score and get
                better job matches.
              </p>
            </div>
          </div>
          <Button
            className="shrink-0 rounded-xl px-5"
            render={<Link href={ROUTES.recommendations} />}
          >
            Explore Matching Jobs
            <ArrowRight className="ml-2 size-4" />
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
