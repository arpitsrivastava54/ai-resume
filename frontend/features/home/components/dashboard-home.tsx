"use client";

import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import {
  ArrowRight,
  BriefcaseBusiness,
  CheckCircle2,
  Compass,
  FileText,
  FileUp,
  MapPin,
  PlusCircle,
  Sparkles,
  Target,
  User,
  Zap,
} from "lucide-react";

import { ResumeCardIllustration } from "@/components/shared/resume-illustration";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { listMyJobs } from "@/features/jobs/services/job-service";
import type { JobResponse } from "@/features/jobs/types";
import { getRecommendations } from "@/features/recommendations/services/recommendation-service";
import { getResumeScore, listResumes } from "@/features/resume/services/resume-service";
import { ROUTES } from "@/lib/routes";
import { useAuthStore } from "@/stores/auth-store";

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

function getScoreTier(score: number) {
  if (score >= 75) return "+ Strong";
  if (score >= 55) return "Good";
  return "Needs Work";
}

function CompanyAvatar({ name }: { name: string }) {
  const letter = (name.trim()[0] ?? "J").toUpperCase();
  return (
    <div className="flex size-10 shrink-0 items-center justify-center rounded-xl border border-slate-200/80 bg-gradient-to-br from-blue-50 to-indigo-50 text-sm font-bold text-blue-700">
      {letter}
    </div>
  );
}

export function DashboardHome() {
  const candidate = useAuthStore((s) => s.candidate);

  const resumesQuery = useQuery({
    queryKey: ["resumes"],
    queryFn: listResumes,
  });
  const scoreQuery = useQuery({
    queryKey: ["resume-score"],
    queryFn: getResumeScore,
    retry: false,
  });
  const recsQuery = useQuery({
    queryKey: ["recommendations"],
    queryFn: getRecommendations,
  });
  const jobsQuery = useQuery({
    queryKey: ["jobs"],
    queryFn: listMyJobs,
  });

  const activeResume =
    resumesQuery.data?.items.find((r) => r.is_active) ??
    resumesQuery.data?.items[0] ??
    null;

  const jobsById = useMemo(() => {
    const map = new Map<string, JobResponse>();
    for (const job of jobsQuery.data?.items ?? []) {
      map.set(job.id, job);
    }
    return map;
  }, [jobsQuery.data?.items]);

  const allRecs = recsQuery.data?.recommendations ?? [];
  const topRecs = allRecs.slice(0, 3);
  const firstName = candidate?.full_name?.split(" ")[0] ?? "there";
  const scoreValue = scoreQuery.data ? Math.round(scoreQuery.data.overall_score) : null;

  return (
    <div className="flex flex-col gap-6 pt-1">
      {/* Greeting */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Welcome back, {firstName} <span aria-hidden>👋</span>
        </h1>
        <p className="mt-1.5 text-sm text-slate-600">
          Your AI career copilot — analyze your resume, discover matching jobs,
          and grow your career.
        </p>
      </div>

      {/* Main 2-column grid matching reference Home */}
      <div className="grid gap-5 lg:grid-cols-12">
        {/* Left 8 columns */}
        <div className="flex flex-col gap-5 lg:col-span-8">
          {/* Hero Banner */}
          <Card className="cm-card cm-hero-gradient overflow-hidden border-blue-100/80">
            <CardContent className="flex flex-col items-start justify-between gap-6 p-6 sm:flex-row sm:items-center">
              <div className="space-y-3">
                <h2 className="text-xl font-bold tracking-tight text-slate-900 sm:text-[22px]">
                  Your resume + AI ={" "}
                  <span className="text-primary">Better opportunities</span>
                </h2>
                <ul className="space-y-2 text-sm text-slate-700">
                  <li className="flex items-center gap-2.5">
                    <CheckCircle2 className="size-4 shrink-0 text-emerald-500" />
                    <span>Understand your resume strength</span>
                  </li>
                  <li className="flex items-center gap-2.5">
                    <CheckCircle2 className="size-4 shrink-0 text-emerald-500" />
                    <span>Get job recommendations that fit</span>
                  </li>
                  <li className="flex items-center gap-2.5">
                    <CheckCircle2 className="size-4 shrink-0 text-emerald-500" />
                    <span>See skill gaps and how to improve</span>
                  </li>
                </ul>
              </div>

              <div className="relative flex shrink-0 flex-col items-center self-center sm:pr-2">
                <ResumeCardIllustration />
                <div className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-blue-100 bg-white/95 px-3 py-1 text-xs font-semibold text-blue-700 shadow-xs">
                  <Sparkles className="size-3.5 text-blue-600" />
                  AI Analysis
                </div>
              </div>
            </CardContent>
          </Card>

          {/* 3 KPI Cards Row */}
          <div className="grid gap-4 sm:grid-cols-3">
            {/* KPI 1: Resume Status */}
            <Card className="cm-card cm-mint-card">
              <CardContent className="flex h-full flex-col justify-between gap-4 p-5">
                <div className="space-y-2">
                  <div className="flex items-center gap-2 text-sm font-semibold text-slate-700">
                    <span className="flex size-7 items-center justify-center rounded-lg bg-emerald-100/80 text-emerald-600">
                      <FileText className="size-4" />
                    </span>
                    Resume Status
                  </div>

                  {resumesQuery.isLoading ? (
                    <Skeleton className="h-12 w-full" />
                  ) : activeResume ? (
                    <div className="pt-1">
                      <div className="flex items-center gap-1.5">
                        <span className="text-lg font-bold text-slate-900">
                          {activeResume.status === "ready"
                            ? "Resume Ready"
                            : activeResume.status === "processing"
                              ? "Analyzing..."
                              : "Resume Uploaded"}
                        </span>
                        {activeResume.status === "ready" ? (
                          <CheckCircle2 className="size-4 text-emerald-500" />
                        ) : null}
                      </div>
                      <p className="mt-1 text-xs text-slate-500">
                        Last updated: {formatDate(activeResume.updated_at)}
                      </p>
                    </div>
                  ) : (
                    <div className="pt-1">
                      <p className="text-base font-bold text-slate-900">
                        No Resume Yet
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        Upload a PDF or DOCX to begin
                      </p>
                    </div>
                  )}
                </div>

                <Button
                  variant="outline"
                  size="sm"
                  className="w-fit rounded-xl border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  render={
                    <Link
                      href={activeResume ? ROUTES.profile : ROUTES.resumeUpload}
                    />
                  }
                >
                  {activeResume ? "View Profile" : "Upload Resume"}
                  <ArrowRight className="ml-1 size-3.5" />
                </Button>
              </CardContent>
            </Card>

            {/* KPI 2: Resume Score */}
            <Card className="cm-card cm-blue-card">
              <CardContent className="flex h-full flex-col justify-between gap-4 p-5">
                <div className="space-y-2.5">
                  <div className="flex items-center gap-2 text-sm font-semibold text-slate-700">
                    <span className="flex size-7 items-center justify-center rounded-lg bg-blue-100/80 text-blue-600">
                      <Target className="size-4" />
                    </span>
                    Resume Score
                  </div>

                  {scoreQuery.isLoading ? (
                    <Skeleton className="h-14 w-full" />
                  ) : scoreValue !== null ? (
                    <>
                      <div className="flex items-center justify-between gap-2 pt-0.5">
                        <div className="flex items-baseline gap-0.5">
                          <span className="text-3xl font-extrabold tabular-nums text-slate-900">
                            {scoreValue}
                          </span>
                          <span className="text-xs font-medium text-slate-400">
                            /100
                          </span>
                        </div>
                        <Badge className="rounded-full border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700 hover:bg-emerald-50">
                          {getScoreTier(scoreValue)}
                        </Badge>
                      </div>
                      <Progress
                        value={scoreValue}
                        className="h-2 bg-slate-100"
                        indicatorClassName="bg-emerald-500"
                      />
                    </>
                  ) : (
                    <p className="pt-1 text-xs text-slate-500">
                      Score appears once your resume finishes processing.
                    </p>
                  )}
                </div>

                <Button
                  variant="outline"
                  size="sm"
                  className="w-fit rounded-xl border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  render={<Link href={ROUTES.resumeScore} />}
                >
                  View Detailed Report
                  <ArrowRight className="ml-1 size-3.5" />
                </Button>
              </CardContent>
            </Card>

            {/* KPI 3: Top Matches */}
            <Card className="cm-card cm-lavender-card">
              <CardContent className="flex h-full flex-col justify-between gap-4 p-5">
                <div className="space-y-2">
                  <div className="flex items-center gap-2 text-sm font-semibold text-slate-700">
                    <span className="flex size-7 items-center justify-center rounded-lg bg-indigo-100/80 text-indigo-600">
                      <BriefcaseBusiness className="size-4" />
                    </span>
                    Top Matches
                  </div>

                  {recsQuery.isLoading ? (
                    <Skeleton className="h-12 w-full" />
                  ) : (
                    <div className="pt-0.5">
                      <p className="text-3xl font-extrabold tabular-nums text-slate-900">
                        {allRecs.length}
                      </p>
                      <p className="mt-0.5 text-xs text-slate-500">
                        Jobs match your profile
                      </p>
                    </div>
                  )}
                </div>

                <Button
                  variant="outline"
                  size="sm"
                  className="w-fit rounded-xl border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  render={<Link href={ROUTES.recommendations} />}
                >
                  Explore Jobs
                  <ArrowRight className="ml-1 size-3.5" />
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Quick Actions */}
          <Card className="cm-card">
            <CardContent className="p-5">
              <h3 className="mb-3.5 text-base font-bold text-slate-900">
                Quick Actions
              </h3>
              <div className="grid gap-3 sm:grid-cols-2 md:grid-cols-4">
                <Link
                  href={ROUTES.resumeUpload}
                  className="group flex flex-col gap-2.5 rounded-xl border border-blue-200/80 bg-blue-50/60 p-4 transition-all hover:border-blue-300 hover:bg-blue-50"
                >
                  <span className="flex size-8 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
                    <FileUp className="size-4" />
                  </span>
                  <span className="text-sm font-semibold text-slate-900">
                    Upload / Update Resume
                  </span>
                </Link>

                <Link
                  href={ROUTES.jobNew}
                  className="group flex flex-col gap-2.5 rounded-xl border border-slate-200/90 bg-white p-4 transition-all hover:border-blue-200 hover:bg-slate-50/60"
                >
                  <span className="flex size-8 items-center justify-center rounded-lg bg-slate-100 text-blue-600">
                    <PlusCircle className="size-4" />
                  </span>
                  <div>
                    <span className="block text-sm font-semibold text-slate-900">
                      Add a Job
                    </span>
                    <span className="text-xs text-slate-500">(Paste JD)</span>
                  </div>
                </Link>

                <Link
                  href={ROUTES.profile}
                  className="group flex flex-col gap-2.5 rounded-xl border border-slate-200/90 bg-white p-4 transition-all hover:border-blue-200 hover:bg-slate-50/60"
                >
                  <span className="flex size-8 items-center justify-center rounded-lg bg-slate-100 text-blue-600">
                    <User className="size-4" />
                  </span>
                  <span className="text-sm font-semibold text-slate-900">
                    View My Profile
                  </span>
                </Link>

                <Link
                  href={ROUTES.recommendations}
                  className="group flex flex-col gap-2.5 rounded-xl border border-slate-200/90 bg-white p-4 transition-all hover:border-blue-200 hover:bg-slate-50/60"
                >
                  <span className="flex size-8 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
                    <Zap className="size-4" />
                  </span>
                  <span className="text-sm font-semibold text-slate-900">
                    Get Job Recommendations
                  </span>
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Right 4 columns: Recommended for You */}
        <div className="lg:col-span-4">
          <Card className="cm-card h-full">
            <CardContent className="flex h-full flex-col p-5">
              <div className="mb-4 flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-900">
                  Recommended for You
                </h3>
                <Link
                  href={ROUTES.recommendations}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-primary hover:underline"
                >
                  View All <ArrowRight className="size-3.5" />
                </Link>
              </div>

              {recsQuery.isLoading ? (
                <div className="space-y-3">
                  <Skeleton className="h-24 w-full rounded-xl" />
                  <Skeleton className="h-24 w-full rounded-xl" />
                  <Skeleton className="h-24 w-full rounded-xl" />
                </div>
              ) : topRecs.length ? (
                <div className="flex flex-col gap-3">
                  {topRecs.map((item) => {
                    const job = jobsById.get(item.job_id);
                    const info = job?.profile?.data?.job_information;
                    const title =
                      info?.title || job?.title_hint || `Matched Role #${item.rank}`;
                    const company =
                      info?.company || job?.company_hint || "Company";
                    const workMode = info?.work_mode || "Remote";
                    const location =
                      info?.location?.city ||
                      info?.location?.country ||
                      workMode;
                    const primarySkill = item.matched_skills[0];

                    return (
                      <Link
                        key={item.job_id}
                        href={ROUTES.recommendationDetail(item.job_id)}
                        className="group rounded-xl border border-slate-200/80 bg-white p-3.5 transition-all hover:border-blue-200 hover:bg-blue-50/20 hover:shadow-xs"
                      >
                        <div className="flex items-start justify-between gap-2.5">
                          <div className="flex min-w-0 items-start gap-3">
                            <CompanyAvatar name={company} />
                            <div className="min-w-0">
                              <p className="truncate text-sm font-bold text-slate-900 group-hover:text-primary">
                                {title}
                              </p>
                              <p className="truncate text-xs text-slate-500">
                                {company}
                              </p>
                            </div>
                          </div>
                          <Badge className="shrink-0 rounded-full border-emerald-200 bg-emerald-50 px-2 py-0.5 text-[11px] font-bold text-emerald-700 hover:bg-emerald-50">
                            {Math.round(item.match_score)}% Match
                          </Badge>
                        </div>

                        <div className="mt-3 flex flex-wrap items-center gap-3 text-[11px] text-slate-500">
                          <span className="inline-flex items-center gap-1 capitalize">
                            <MapPin className="size-3 text-slate-400" />
                            {location}
                          </span>
                          {primarySkill ? (
                            <span className="inline-flex items-center gap-1">
                              <Compass className="size-3 text-slate-400" />
                              {primarySkill}
                            </span>
                          ) : null}
                        </div>
                      </Link>
                    );
                  })}
                </div>
              ) : (
                <div className="flex flex-1 flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 p-6 text-center">
                  <BriefcaseBusiness className="size-8 text-slate-300" />
                  <p className="mt-2 text-sm font-semibold text-slate-700">
                    No recommendations yet
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Paste a job description and run matching to see top roles.
                  </p>
                  <Button
                    size="sm"
                    className="mt-4 rounded-xl"
                    render={<Link href={ROUTES.jobNew} />}
                  >
                    Add Job (Paste JD)
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
