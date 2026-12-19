"use client";

import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  AlertTriangle,
  Bookmark,
  BriefcaseBusiness,
  CheckCircle2,
  ChevronRight,
  ExternalLink,
  FileText,
  MapPin,
  RefreshCw,
  Search,
  Sparkles,
} from "lucide-react";
import { toast } from "sonner";

import { EmptyState } from "@/components/shared/empty-state";
import { ScoreRing } from "@/components/shared/score-ring";
import { SkillChip } from "@/components/shared/skill-chip";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { listMyJobs } from "@/features/jobs/services/job-service";
import type { JobResponse } from "@/features/jobs/types";
import {
  getRecommendations,
  recomputeRecommendations,
} from "@/features/recommendations/services/recommendation-service";
import type { RecommendationItem } from "@/features/recommendations/types";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";
import { cn } from "@/lib/utils";
import { useSavedJobsStore } from "@/stores/saved-jobs-store";

function CompanyBadge({ name }: { name: string }) {
  const letter = (name.trim()[0] ?? "J").toUpperCase();
  return (
    <div className="flex size-11 shrink-0 items-center justify-center rounded-xl border border-slate-200/80 bg-gradient-to-br from-blue-50 to-indigo-50 text-base font-bold text-blue-700">
      {letter}
    </div>
  );
}

function getJobMeta(item: RecommendationItem, job?: JobResponse) {
  const info = job?.profile?.data?.job_information;
  const title = info?.title || job?.title_hint || `Matched Role #${item.rank}`;
  const company = info?.company || job?.company_hint || "Target Company";
  const workMode = info?.work_mode || "Remote";
  const location =
    [info?.location?.city, info?.location?.country].filter(Boolean).join(", ") ||
    workMode;
  const responsibilities =
    job?.profile?.data?.responsibilities?.slice(0, 4) ??
    (job?.raw_description
      ? job.raw_description
          .split(/\n+/)
          .map((l) => l.replace(/^[-•*]\s*/, "").trim())
          .filter((l) => l.length > 12)
          .slice(0, 3)
      : []);

  return { title, company, workMode, location, responsibilities };
}

export function RecommendationsFeed() {
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<"all" | "saved">("all");
  const [sortBy, setSortBy] = useState<"score" | "rank">("score");
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);

  const savedJobIds = useSavedJobsStore((s) => s.savedJobIds);
  const toggleSaveJob = useSavedJobsStore((s) => s.toggleSaveJob);

  const recsQuery = useQuery({
    queryKey: ["recommendations"],
    queryFn: getRecommendations,
  });

  const jobsQuery = useQuery({
    queryKey: ["jobs"],
    queryFn: listMyJobs,
  });

  const recomputeMutation = useMutation({
    mutationFn: recomputeRecommendations,
    onSuccess: () => {
      toast.success("Recommendations updated");
      void queryClient.invalidateQueries({ queryKey: ["recommendations"] });
    },
    onError: (err) => {
      toast.error(
        err instanceof ApiError ? err.message : "Could not recompute matches",
      );
    },
  });

  const jobsById = useMemo(() => {
    const map = new Map<string, JobResponse>();
    for (const job of jobsQuery.data?.items ?? []) {
      map.set(job.id, job);
    }
    return map;
  }, [jobsQuery.data?.items]);

  const items = useMemo(
    () => recsQuery.data?.recommendations ?? [],
    [recsQuery.data?.recommendations],
  );

  const filteredItems = useMemo(() => {
    const base =
      tab === "saved"
        ? items.filter((item) => savedJobIds.includes(item.job_id))
        : items;
    return [...base].sort((a, b) =>
      sortBy === "score" ? b.match_score - a.match_score : a.rank - b.rank,
    );
  }, [items, savedJobIds, sortBy, tab]);

  const activeItem =
    filteredItems.find((i) => i.job_id === selectedJobId) ??
    filteredItems[0] ??
    null;

  if (recsQuery.isLoading) {
    return (
      <div className="space-y-4 pt-2">
        <Skeleton className="h-10 w-72" />
        <Skeleton className="h-28 w-full rounded-2xl" />
        <div className="grid gap-5 lg:grid-cols-12">
          <Skeleton className="h-96 rounded-2xl lg:col-span-5" />
          <Skeleton className="h-96 rounded-2xl lg:col-span-7" />
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-5 pt-1">
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Job Recommendations
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            AI-matched job opportunities based on your resume, skills, and
            career preferences.
          </p>
        </div>
        <Button
          variant="outline"
          className="rounded-xl border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
          onClick={() => recomputeMutation.mutate()}
          disabled={recomputeMutation.isPending}
        >
          <RefreshCw
            className={`mr-1.5 size-3.5 ${recomputeMutation.isPending ? "animate-spin" : ""}`}
          />
          {recomputeMutation.isPending ? "Matching..." : "Recompute Matches"}
        </Button>
      </div>

      {/* Hero Banner */}
      <Card className="cm-card cm-hero-gradient overflow-hidden border-blue-100/80">
        <CardContent className="flex items-center justify-between gap-6 p-5 sm:px-7">
          <div className="flex items-center gap-5">
            <div className="relative hidden size-16 shrink-0 items-center justify-center rounded-2xl border border-blue-100 bg-white/90 shadow-xs sm:flex">
              <FileText className="size-7 text-blue-500" />
              <span className="absolute -right-1.5 -bottom-1.5 flex size-7 items-center justify-center rounded-full bg-blue-600 text-white shadow-sm">
                <Search className="size-3.5" />
              </span>
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900 sm:text-xl">
                {items.length} {items.length === 1 ? "Job" : "Jobs"} Matched for
                You
              </h2>
              <p className="mt-0.5 text-sm text-slate-600">
                Personalized job recommendations with match score, skills gap,
                and AI explanation.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {!items.length ? (
        <EmptyState
          icon={BriefcaseBusiness}
          title="No recommendations yet"
          description="Upload a resume, paste a few job descriptions, then recompute matches."
          action={
            <div className="flex flex-wrap justify-center gap-2">
              <Button className="rounded-xl" render={<Link href={ROUTES.resumeUpload} />}>
                Upload resume
              </Button>
              <Button
                variant="outline"
                className="rounded-xl"
                render={<Link href={ROUTES.jobNew} />}
              >
                Add Job (Paste JD)
              </Button>
              <Button
                variant="secondary"
                className="rounded-xl"
                onClick={() => recomputeMutation.mutate()}
                disabled={recomputeMutation.isPending}
              >
                Recompute matches
              </Button>
            </div>
          }
        />
      ) : (
        <>
          {/* Filter Tabs + Sort */}
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200/80 pb-2">
            <Tabs
              value={tab}
              onValueChange={(v) => setTab(v as "all" | "saved")}
            >
              <TabsList variant="line" className="gap-4">
                <TabsTrigger
                  value="all"
                  className="gap-2 px-1 pb-2.5 text-sm font-semibold text-slate-500 data-active:text-primary after:bg-primary"
                >
                  <Sparkles className="size-4" />
                  Recommended Jobs ({items.length})
                </TabsTrigger>
                <TabsTrigger
                  value="saved"
                  className="gap-2 px-1 pb-2.5 text-sm font-semibold text-slate-500 data-active:text-primary after:bg-primary"
                >
                  <Bookmark className="size-4" />
                  Saved Jobs (
                  {items.filter((i) => savedJobIds.includes(i.job_id)).length})
                </TabsTrigger>
              </TabsList>
            </Tabs>

            <div className="flex items-center gap-2 text-xs text-slate-500">
              <span>Sort by:</span>
              <Select
                value={sortBy}
                onValueChange={(v) => setSortBy(v as "score" | "rank")}
              >
                <SelectTrigger className="h-8 w-36 rounded-xl bg-white text-xs font-semibold text-slate-800">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="score">Best Match</SelectItem>
                  <SelectItem value="rank">Rank Order</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          {!filteredItems.length ? (
            <EmptyState
              icon={Bookmark}
              title="No saved jobs yet"
              description="Click the bookmark icon or Save Job button on any recommendation to save it here."
              action={
                <Button
                  variant="outline"
                  className="rounded-xl"
                  onClick={() => setTab("all")}
                >
                  Browse Recommended Jobs
                </Button>
              }
            />
          ) : (
            <div className="grid gap-5 lg:grid-cols-12">
              {/* Left Master List */}
              <div className="flex flex-col gap-3 lg:col-span-5">
                {filteredItems.map((item) => {
                  const job = jobsById.get(item.job_id);
                  const meta = getJobMeta(item, job);
                  const isSelected = activeItem?.job_id === item.job_id;

                  return (
                    <button
                      key={item.job_id}
                      type="button"
                      onClick={() => setSelectedJobId(item.job_id)}
                      className={cn(
                        "w-full rounded-2xl border p-4 text-left transition-all",
                        isSelected
                          ? "border-blue-400 bg-blue-50/60 shadow-xs ring-1 ring-blue-400/30"
                          : "border-slate-200/90 bg-white hover:border-blue-200 hover:bg-slate-50/40",
                      )}
                    >
                      <div className="flex items-start justify-between gap-2.5">
                        <div className="flex min-w-0 items-start gap-3">
                          <CompanyBadge name={meta.company} />
                          <div className="min-w-0">
                            <p className="truncate text-sm font-bold text-slate-900">
                              {meta.title}
                            </p>
                            <p className="truncate text-xs text-slate-500">
                              {meta.company}
                            </p>
                          </div>
                        </div>
                        <div className="flex shrink-0 items-center gap-1.5">
                          <Badge className="rounded-full border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-xs font-bold text-emerald-700 hover:bg-emerald-50">
                            {Math.round(item.match_score)}% Match
                          </Badge>
                          <ChevronRight className="size-4 text-slate-400" />
                        </div>
                      </div>

                      <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                        <span className="inline-flex items-center gap-1 capitalize">
                          <MapPin className="size-3.5 text-slate-400" />
                          {meta.location}
                        </span>
                        <span className="inline-flex items-center gap-1 capitalize">
                          <BriefcaseBusiness className="size-3.5 text-slate-400" />
                          {meta.workMode}
                        </span>
                      </div>
                    </button>
                  );
                })}
              </div>

              {/* Right Detail Pane */}
              {activeItem ? (
                <div className="lg:col-span-7">
                  {(() => {
                    const job = jobsById.get(activeItem.job_id);
                    const meta = getJobMeta(activeItem, job);
                    const isSaved = savedJobIds.includes(activeItem.job_id);

                    return (
                      <Card className="cm-card sticky top-6">
                        <CardContent className="space-y-6 p-6">
                          {/* Job Header */}
                          <div className="flex items-start justify-between gap-4 border-b border-slate-100 pb-5">
                            <div className="flex items-start gap-3.5">
                              <CompanyBadge name={meta.company} />
                              <div>
                                <h2 className="text-xl font-bold text-slate-900">
                                  {meta.title}
                                </h2>
                                <p className="text-sm text-slate-500">
                                  {meta.company} · {meta.location}
                                </p>
                              </div>
                            </div>

                            <div className="flex items-center gap-2">
                              <Button
                                variant="outline"
                                size="icon"
                                className={cn(
                                  "size-9 rounded-xl",
                                  isSaved &&
                                    "border-blue-200 bg-blue-50 text-blue-600",
                                )}
                                onClick={() => {
                                  toggleSaveJob(activeItem.job_id);
                                  toast.success(
                                    isSaved
                                      ? "Removed from saved jobs"
                                      : "Job saved",
                                  );
                                }}
                                aria-label={isSaved ? "Unsave job" : "Save job"}
                              >
                                <Bookmark
                                  className={cn(
                                    "size-4",
                                    isSaved && "fill-current",
                                  )}
                                />
                              </Button>
                              <Button
                                variant="outline"
                                size="icon"
                                className="size-9 rounded-xl"
                                render={
                                  <Link
                                    href={ROUTES.recommendationDetail(
                                      activeItem.job_id,
                                    )}
                                  />
                                }
                                aria-label="Open full match report"
                              >
                                <ExternalLink className="size-4" />
                              </Button>
                            </div>
                          </div>

                          {/* Match Score Ring + Why this job matches you */}
                          <div className="flex flex-col items-center gap-5 sm:flex-row sm:items-stretch">
                            <div className="flex shrink-0 items-center justify-center px-2">
                              <ScoreRing
                                score={activeItem.match_score}
                                label="Match Score"
                                size="md"
                              />
                            </div>
                            <div className="flex-1 rounded-2xl border border-emerald-100 bg-emerald-50/60 p-4">
                              <div className="mb-1.5 flex items-center gap-2 text-sm font-bold text-slate-900">
                                <Sparkles className="size-4 text-emerald-600" />
                                Why this job matches you
                              </div>
                              <p className="text-sm leading-relaxed text-slate-700">
                                {activeItem.explanation?.summary ??
                                  "Your profile skills and experience align closely with this role's requirements."}
                              </p>
                            </div>
                          </div>

                          {/* Matched vs Missing Skills */}
                          <div className="grid gap-5 border-t border-slate-100 pt-5 sm:grid-cols-2">
                            <div className="space-y-2.5">
                              <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
                                <CheckCircle2 className="size-4 text-emerald-500" />
                                Matched Skills ({activeItem.matched_skills.length})
                              </div>
                              <div className="flex flex-wrap gap-1.5">
                                {activeItem.matched_skills.length ? (
                                  activeItem.matched_skills.map((skill) => (
                                    <SkillChip
                                      key={skill}
                                      label={skill}
                                      tone="matched"
                                    />
                                  ))
                                ) : (
                                  <span className="text-xs text-slate-500">
                                    None listed
                                  </span>
                                )}
                              </div>
                            </div>

                            <div className="space-y-2.5">
                              <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
                                <AlertTriangle className="size-4 text-amber-500" />
                                Missing Skills (
                                {activeItem.missing_required_skills.length})
                              </div>
                              <div className="flex flex-wrap gap-1.5">
                                {activeItem.missing_required_skills.length ? (
                                  activeItem.missing_required_skills.map(
                                    (skill) => (
                                      <SkillChip
                                        key={skill}
                                        label={skill}
                                        tone="missing"
                                      />
                                    ),
                                  )
                                ) : (
                                  <span className="text-xs text-emerald-700">
                                    No critical gaps detected
                                  </span>
                                )}
                              </div>
                            </div>
                          </div>

                          {/* Job Description Summary */}
                          {meta.responsibilities.length ? (
                            <div className="space-y-2.5 border-t border-slate-100 pt-5">
                              <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
                                <FileText className="size-4 text-blue-600" />
                                Job Description (Summary)
                              </div>
                              <ul className="space-y-1.5 text-sm text-slate-600">
                                {meta.responsibilities.map((line) => (
                                  <li
                                    key={line}
                                    className="flex items-start gap-2"
                                  >
                                    <span className="mt-2 size-1.5 shrink-0 rounded-full bg-blue-500" />
                                    <span>{line}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          ) : null}

                          {/* Action Buttons */}
                          <div className="flex flex-wrap gap-3 border-t border-slate-100 pt-4">
                            <Button
                              className="flex-1 rounded-xl"
                              onClick={() => {
                                toggleSaveJob(activeItem.job_id);
                                toast.success(
                                  isSaved
                                    ? "Removed from saved jobs"
                                    : "Job saved",
                                );
                              }}
                            >
                              <Bookmark
                                className={cn(
                                  "mr-2 size-4",
                                  isSaved && "fill-current",
                                )}
                              />
                              {isSaved ? "Saved" : "Save Job"}
                            </Button>
                            <Button
                              variant="outline"
                              className="flex-1 rounded-xl border-slate-200 bg-white"
                              render={
                                <Link
                                  href={ROUTES.recommendationDetail(
                                    activeItem.job_id,
                                  )}
                                />
                              }
                            >
                              <ExternalLink className="mr-2 size-4" />
                              View Full JD
                            </Button>
                          </div>
                        </CardContent>
                      </Card>
                    );
                  })()}
                </div>
              ) : null}
            </div>
          )}
        </>
      )}
    </div>
  );
}
