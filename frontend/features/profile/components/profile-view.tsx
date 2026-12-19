"use client";

import { useMemo } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import {
  AlertCircle,
  BriefcaseBusiness,
  CheckCircle2,
  Code2,
  ExternalLink,
  FileText,
  GraduationCap,
  Layers,
  Mail,
  MapPin,
  Pencil,
  Phone,
  Plus,
  RefreshCw,
  SlidersHorizontal,
  Sparkles,
  User,
} from "lucide-react";
import { toast } from "sonner";

import { EmptyState } from "@/components/shared/empty-state";
import { ResumeCardIllustration } from "@/components/shared/resume-illustration";
import { ScoreRing } from "@/components/shared/score-ring";
import { SkillChip } from "@/components/shared/skill-chip";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { PreferencesForm } from "@/features/candidate/components/preferences-form";
import {
  getMyProfile,
  rebuildMyProfile,
} from "@/features/profile/services/profile-service";
import { listResumes } from "@/features/resume/services/resume-service";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";

function getInitials(name?: string | null): string {
  if (!name) return "CM";
  const parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[0][0] ?? ""}${parts[parts.length - 1][0] ?? ""}`.toUpperCase();
}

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

export function ProfileView() {
  const queryClient = useQueryClient();

  const profileQuery = useQuery({
    queryKey: ["profile"],
    queryFn: getMyProfile,
    retry: false,
  });

  const resumesQuery = useQuery({
    queryKey: ["resumes"],
    queryFn: listResumes,
  });

  const rebuildMutation = useMutation({
    mutationFn: rebuildMyProfile,
    onSuccess: () => {
      toast.success("Profile rebuilt from active resume");
      void queryClient.invalidateQueries({ queryKey: ["profile"] });
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Rebuild failed");
    },
  });

  const activeResume =
    resumesQuery.data?.items.find((r) => r.is_active) ??
    resumesQuery.data?.items[0] ??
    null;

  const completeness = useMemo(() => {
    const p = profileQuery.data?.profile;
    if (!p) return 0;
    let score = 20;
    if (p.identity?.name && p.identity?.email) score += 15;
    if (p.professional_summary) score += 15;
    if ((p.skills ?? []).length >= 3) score += 15;
    if ((p.experience ?? []).length >= 1) score += 15;
    if ((p.education ?? []).length >= 1) score += 10;
    if ((p.projects ?? []).length >= 1) score += 10;
    return Math.min(100, score);
  }, [profileQuery.data?.profile]);

  if (profileQuery.isLoading) {
    return (
      <div className="space-y-5 pt-2">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-36 w-full rounded-2xl" />
        <div className="grid gap-4 lg:grid-cols-3">
          <Skeleton className="h-44 rounded-2xl lg:col-span-2" />
          <Skeleton className="h-44 rounded-2xl" />
        </div>
      </div>
    );
  }

  if (profileQuery.isError || !profileQuery.data) {
    return (
      <EmptyState
        icon={User}
        title="Profile not ready yet"
        description="Upload and process a resume first. CareerMatch AI builds your structured profile from your active resume."
        action={
          <Button className="rounded-xl" render={<Link href={ROUTES.resumeUpload} />}>
            Upload resume
          </Button>
        }
      />
    );
  }

  const profile = profileQuery.data.profile;
  const skills = profile.skills ?? [];
  const experience = profile.experience ?? [];
  const projects = profile.projects ?? [];
  const education = profile.education ?? [];
  const certifications = profile.certifications ?? [];
  const primaryRole = experience[0]?.title ?? "Candidate Profile";

  const insights = [
    skills.length >= 5
      ? { ok: true, text: `Strong tech skill set (${skills.slice(0, 3).join(", ")})` }
      : { ok: false, text: "Add more core skills to improve match accuracy" },
    experience.length >= 1
      ? { ok: true, text: `${experience.length}+ relevant experience ${experience.length === 1 ? "entry" : "entries"}` }
      : { ok: false, text: "Add work or internship experience" },
    projects.length >= 1
      ? { ok: true, text: "Good project portfolio" }
      : { ok: false, text: "Add top projects with technologies used" },
    certifications.length >= 1
      ? { ok: true, text: "Certifications verified on profile" }
      : { ok: false, text: "Consider adding certifications" },
    profile.professional_summary
      ? { ok: true, text: "Clear professional summary included" }
      : { ok: false, text: "Add a short career goal / summary" },
  ];

  return (
    <div className="flex flex-col gap-5 pt-1">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          My Profile
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Your AI-generated professional profile, based on your resume and
          preferences.
        </p>
      </div>

      {/* Tabs matching reference: Profile Overview | Resume (Original) | Preferences + Edit/Rebuild button */}
      <Tabs defaultValue="overview" className="w-full">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200/80 pb-2">
          <TabsList variant="line" className="gap-4">
            <TabsTrigger
              value="overview"
              className="gap-2 px-1 pb-2.5 text-sm font-semibold text-slate-500 data-active:text-primary after:bg-primary"
            >
              <User className="size-4" />
              Profile Overview
            </TabsTrigger>
            <TabsTrigger
              value="resume"
              className="gap-2 px-1 pb-2.5 text-sm font-semibold text-slate-500 data-active:text-primary after:bg-primary"
            >
              <FileText className="size-4" />
              Resume (Original)
            </TabsTrigger>
            <TabsTrigger
              value="preferences"
              className="gap-2 px-1 pb-2.5 text-sm font-semibold text-slate-500 data-active:text-primary after:bg-primary"
            >
              <SlidersHorizontal className="size-4" />
              Preferences
            </TabsTrigger>
          </TabsList>

          <Button
            variant="outline"
            size="sm"
            className="rounded-xl border-slate-200 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50"
            onClick={() => rebuildMutation.mutate()}
            disabled={rebuildMutation.isPending}
          >
            <RefreshCw
              className={`mr-1.5 size-3.5 ${rebuildMutation.isPending ? "animate-spin" : ""}`}
            />
            {rebuildMutation.isPending ? "Rebuilding..." : "Rebuild Profile"}
          </Button>
        </div>

        {/* Tab 1: Profile Overview */}
        <TabsContent value="overview" className="mt-5 space-y-5">
          {/* Top Row: Hero Profile Card + Resume Status */}
          <div className="grid gap-5 lg:grid-cols-12">
            <Card className="cm-card cm-hero-gradient border-blue-100/80 lg:col-span-8">
              <CardContent className="flex flex-col items-start justify-between gap-5 p-6 sm:flex-row sm:items-center">
                <div className="flex items-center gap-5">
                  <div className="relative">
                    <Avatar className="size-20 border-4 border-white shadow-sm">
                      <AvatarFallback className="text-xl font-bold">
                        {getInitials(profile.identity?.name)}
                      </AvatarFallback>
                    </Avatar>
                    <span className="absolute right-0 bottom-0 flex size-6 items-center justify-center rounded-full bg-emerald-500 text-white ring-2 ring-white">
                      <CheckCircle2 className="size-3.5" />
                    </span>
                  </div>

                  <div className="space-y-1.5">
                    <h2 className="text-xl font-bold text-slate-900 sm:text-2xl">
                      {profile.identity?.name ?? "Candidate"}
                    </h2>
                    <p className="text-sm font-medium text-slate-600">
                      {primaryRole}
                    </p>
                    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 pt-0.5 text-xs text-slate-500">
                      {profile.identity?.phone ? (
                        <span className="inline-flex items-center gap-1.5">
                          <Phone className="size-3.5 text-slate-400" />
                          {profile.identity.phone}
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1.5">
                          <MapPin className="size-3.5 text-slate-400" />
                          Profile Verified
                        </span>
                      )}
                      {profile.identity?.email ? (
                        <span className="inline-flex items-center gap-1.5">
                          <Mail className="size-3.5 text-slate-400" />
                          {profile.identity.email}
                        </span>
                      ) : null}
                    </div>
                  </div>
                </div>

                <div className="hidden shrink-0 sm:block">
                  <ResumeCardIllustration showLabel={false} />
                </div>
              </CardContent>
            </Card>

            <Card className="cm-card cm-mint-card lg:col-span-4">
              <CardContent className="flex h-full items-center justify-between gap-4 p-6">
                <div className="space-y-2">
                  <div className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <span className="flex size-7 items-center justify-center rounded-lg bg-emerald-100 text-emerald-600">
                      <FileText className="size-4" />
                    </span>
                    Resume Status
                  </div>
                  <div className="flex items-center gap-2 pt-1">
                    <CheckCircle2 className="size-5 shrink-0 text-emerald-500" />
                    <span className="text-base font-bold text-slate-900">
                      {activeResume?.status === "ready"
                        ? "Resume Analyzed"
                        : "Resume Active"}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500">
                    Last updated:{" "}
                    {formatDate(
                      activeResume?.updated_at ?? profileQuery.data.updated_at,
                    )}
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Middle Row: Professional Summary + Profile Completeness */}
          <div className="grid gap-5 lg:grid-cols-12">
            <Card className="cm-card lg:col-span-8">
              <CardContent className="p-6">
                <div className="mb-3 flex items-center justify-between">
                  <div className="flex items-center gap-2.5">
                    <span className="flex size-7 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                      <FileText className="size-4" />
                    </span>
                    <h3 className="text-base font-bold text-slate-900">
                      Professional Summary
                    </h3>
                  </div>
                  <Link
                    href={ROUTES.resumeUpload}
                    className="rounded-lg border border-slate-200 p-1.5 text-slate-400 transition-colors hover:bg-slate-50 hover:text-slate-700"
                    title="Update resume"
                  >
                    <Pencil className="size-3.5" />
                  </Link>
                </div>
                <p className="text-sm leading-relaxed text-slate-600">
                  {profile.professional_summary ??
                    "No professional summary was extracted from your resume yet. Upload an updated resume to populate this section."}
                </p>
              </CardContent>
            </Card>

            <Card className="cm-card lg:col-span-4">
              <CardContent className="p-6">
                <h3 className="mb-3 text-base font-bold text-slate-900">
                  Profile Completeness
                </h3>
                <div className="flex items-center gap-4">
                  <ScoreRing score={completeness} size="sm" />
                  <p className="text-xs leading-relaxed text-slate-600">
                    {completeness >= 90
                      ? "Almost there! Add a few more details to make better job matches."
                      : "Complete your skills, projects, and preferences for stronger matches."}
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Bottom Grid: Skills, Experience, Key Insights, Education, Projects */}
          <div className="grid gap-5 lg:grid-cols-12">
            {/* Left 8 columns */}
            <div className="grid gap-5 sm:grid-cols-2 lg:col-span-8">
              {/* Skills */}
              <Card className="cm-card">
                <CardContent className="p-5">
                  <div className="mb-3.5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="flex size-7 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                        <Code2 className="size-4" />
                      </span>
                      <h3 className="text-base font-bold text-slate-900">
                        Skills
                      </h3>
                    </div>
                    <Link
                      href={ROUTES.resumeUpload}
                      className="rounded-lg border border-slate-200 p-1.5 text-slate-400 hover:bg-slate-50 hover:text-slate-700"
                    >
                      <Pencil className="size-3.5" />
                    </Link>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {skills.length ? (
                      skills.map((skill) => (
                        <SkillChip key={skill} label={skill} tone="blue" />
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">No skills listed.</p>
                    )}
                    <Link
                      href={ROUTES.resumeUpload}
                      className="inline-flex items-center gap-1 rounded-lg border border-dashed border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-600 hover:border-blue-400 hover:text-blue-600"
                    >
                      <Plus className="size-3" /> Update Skills
                    </Link>
                  </div>
                </CardContent>
              </Card>

              {/* Experience */}
              <Card className="cm-card">
                <CardContent className="p-5">
                  <div className="mb-3.5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="flex size-7 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                        <BriefcaseBusiness className="size-4" />
                      </span>
                      <h3 className="text-base font-bold text-slate-900">
                        Experience
                      </h3>
                    </div>
                    {experience.length > 0 ? (
                      <Badge className="rounded-full border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-xs font-semibold text-emerald-700 hover:bg-emerald-50">
                        {experience.length}{" "}
                        {experience.length === 1 ? "Role" : "Roles"}
                      </Badge>
                    ) : null}
                  </div>
                  <div className="space-y-3.5">
                    {experience.length ? (
                      experience.map((job, idx) => (
                        <div
                          key={`${job.company}-${idx}`}
                          className="flex items-start justify-between gap-2 border-b border-slate-100 pb-3 last:border-0 last:pb-0"
                        >
                          <div className="flex items-start gap-2.5">
                            <span className="mt-1.5 size-2 shrink-0 rounded-full bg-blue-600" />
                            <div>
                              <p className="text-sm font-bold text-slate-900">
                                {job.title ?? "Role"}
                              </p>
                              <p className="text-xs text-slate-500">
                                {job.company ?? "Company"}
                              </p>
                            </div>
                          </div>
                          <span className="shrink-0 text-[11px] font-medium text-slate-500">
                            {[
                              job.start_date,
                              job.current ? "Present" : job.end_date,
                            ]
                              .filter(Boolean)
                              .join(" – ")}
                          </span>
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">
                        No experience entries extracted.
                      </p>
                    )}
                  </div>
                </CardContent>
              </Card>

              {/* Education */}
              <Card className="cm-card">
                <CardContent className="p-5">
                  <div className="mb-3.5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="flex size-7 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
                        <GraduationCap className="size-4" />
                      </span>
                      <h3 className="text-base font-bold text-slate-900">
                        Education
                      </h3>
                    </div>
                  </div>
                  <div className="space-y-3">
                    {education.length ? (
                      education.map((edu, idx) => (
                        <div key={`${edu.institution}-${idx}`}>
                          <p className="text-sm font-bold text-slate-900">
                            {edu.degree ?? "Degree"}
                            {edu.field_of_study
                              ? ` – ${edu.field_of_study}`
                              : ""}
                          </p>
                          <p className="mt-0.5 text-xs text-slate-500">
                            {edu.institution}
                          </p>
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">
                        No education entries listed.
                      </p>
                    )}
                  </div>
                </CardContent>
              </Card>

              {/* Projects (Top) */}
              <Card className="cm-card">
                <CardContent className="p-5">
                  <div className="mb-3.5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="flex size-7 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
                        <Layers className="size-4" />
                      </span>
                      <h3 className="text-base font-bold text-slate-900">
                        Projects (Top)
                      </h3>
                    </div>
                  </div>
                  <div className="space-y-2.5">
                    {projects.length ? (
                      projects.slice(0, 3).map((project, idx) => (
                        <div
                          key={`${project.name}-${idx}`}
                          className="flex items-center justify-between gap-2 rounded-xl border border-slate-100 bg-slate-50/70 px-3 py-2.5"
                        >
                          <div className="min-w-0">
                            <p className="truncate text-sm font-semibold text-slate-900">
                              {project.name ?? "Project"}
                            </p>
                            {project.technologies?.length ? (
                              <p className="truncate text-[11px] text-slate-500">
                                {project.technologies.slice(0, 4).join(" · ")}
                              </p>
                            ) : null}
                          </div>
                          <ExternalLink className="size-3.5 shrink-0 text-slate-400" />
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">
                        No projects listed.
                      </p>
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Right 4 columns: Key Insights */}
            <Card className="cm-card lg:col-span-4">
              <CardContent className="p-5">
                <div className="mb-4 flex items-center gap-2">
                  <span className="flex size-7 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
                    <Sparkles className="size-4" />
                  </span>
                  <h3 className="text-base font-bold text-slate-900">
                    Key Insights
                  </h3>
                </div>
                <ul className="divide-y divide-slate-100">
                  {insights.map((item) => (
                    <li
                      key={item.text}
                      className="flex items-start gap-2.5 py-3 text-xs leading-relaxed text-slate-700 first:pt-0 last:pb-0"
                    >
                      {item.ok ? (
                        <CheckCircle2 className="mt-0.5 size-4 shrink-0 text-emerald-500" />
                      ) : (
                        <AlertCircle className="mt-0.5 size-4 shrink-0 text-amber-500" />
                      )}
                      <span>{item.text}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* Tab 2: Resume (Original) */}
        <TabsContent value="resume" className="mt-5">
          <Card className="cm-card">
            <CardContent className="flex flex-col items-start justify-between gap-4 p-6 sm:flex-row sm:items-center">
              <div className="flex items-center gap-4">
                <ResumeCardIllustration showLabel={false} />
                <div className="space-y-1">
                  <h3 className="text-base font-bold text-slate-900">
                    {activeResume?.media.original_filename ?? "No active resume"}
                  </h3>
                  {activeResume ? (
                    <p className="text-xs text-slate-500">
                      {(activeResume.media.file_size_bytes / 1024).toFixed(0)} KB
                      · Updated {formatDate(activeResume.updated_at)}
                    </p>
                  ) : (
                    <p className="text-xs text-slate-500">
                      Upload a PDF or DOCX file to analyze your profile.
                    </p>
                  )}
                </div>
              </div>
              <div className="flex flex-wrap gap-2">
                {activeResume?.media.public_url ? (
                  <Button
                    variant="outline"
                    className="rounded-xl"
                    render={
                      <a
                        href={activeResume.media.public_url}
                        target="_blank"
                        rel="noreferrer"
                      />
                    }
                  >
                    View Resume
                  </Button>
                ) : null}
                <Button
                  className="rounded-xl"
                  render={<Link href={ROUTES.resumeUpload} />}
                >
                  Upload / Replace Resume
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Tab 3: Preferences */}
        <TabsContent value="preferences" className="mt-5">
          <PreferencesForm mode="settings" />
        </TabsContent>
      </Tabs>
    </div>
  );
}
