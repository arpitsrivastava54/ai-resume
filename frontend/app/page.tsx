import Link from "next/link";
import type { Metadata } from "next";
import { ArrowRight, CheckCircle2, Sparkles } from "lucide-react";

import { BrandMark } from "@/components/shared/brand-mark";
import { ResumeCardIllustration } from "@/components/shared/resume-illustration";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { ROUTES } from "@/lib/routes";

export const metadata: Metadata = {
  title: "CareerMatch AI — Your AI career copilot",
};

export default function LandingPage() {
  return (
    <div className="relative flex min-h-screen flex-col overflow-hidden bg-background">
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(37,99,235,0.10),_transparent_55%),radial-gradient(ellipse_at_bottom_right,_rgba(16,185,129,0.10),_transparent_45%)]"
      />
      <header className="relative z-10 mx-auto flex w-full max-w-6xl items-center justify-between px-4 py-5 md:px-6">
        <BrandMark />
        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            className="rounded-xl"
            render={<Link href={ROUTES.login} />}
          >
            Log in
          </Button>
          <Button className="rounded-xl" render={<Link href={ROUTES.signup} />}>
            Get started
          </Button>
        </div>
      </header>

      <main className="relative z-10 mx-auto grid w-full max-w-6xl flex-1 items-center gap-10 px-4 pt-8 pb-20 md:grid-cols-12 md:px-6">
        <div className="space-y-6 md:col-span-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50/80 px-3.5 py-1 text-xs font-semibold text-blue-700">
            <Sparkles className="size-3.5" />
            CareerMatch AI
          </div>
          <h1 className="max-w-2xl text-4xl font-extrabold tracking-tight text-balance text-slate-900 md:text-5xl md:leading-[1.15]">
            Your resume + AI ={" "}
            <span className="text-primary">Better opportunities</span>
          </h1>
          <p className="max-w-xl text-base leading-relaxed text-slate-600 md:text-lg">
            Your AI career copilot — analyze your resume, discover matching
            jobs, see skill gaps, and grow your career.
          </p>
          <div className="flex flex-wrap gap-3 pt-1">
            <Button
              size="lg"
              className="rounded-xl px-6"
              render={<Link href={ROUTES.signup} />}
            >
              Create account
              <ArrowRight className="ml-2 size-4" />
            </Button>
            <Button
              size="lg"
              variant="outline"
              className="rounded-xl bg-white px-6"
              render={<Link href={ROUTES.login} />}
            >
              Log in
            </Button>
          </div>
        </div>

        <div className="md:col-span-5">
          <Card className="cm-card cm-hero-gradient border-blue-100/80">
            <CardContent className="space-y-5 p-7">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-blue-700">
                    AI Copilot
                  </p>
                  <p className="mt-0.5 text-lg font-bold text-slate-900">
                    Resume & Match Clarity
                  </p>
                </div>
                <ResumeCardIllustration />
              </div>
              <ul className="space-y-2.5 text-sm text-slate-700">
                <li className="flex items-center gap-2.5">
                  <CheckCircle2 className="size-4 shrink-0 text-emerald-500" />
                  <span>ATS compatibility & score breakdown</span>
                </li>
                <li className="flex items-center gap-2.5">
                  <CheckCircle2 className="size-4 shrink-0 text-emerald-500" />
                  <span>Ranked job matches with AI explanations</span>
                </li>
                <li className="flex items-center gap-2.5">
                  <CheckCircle2 className="size-4 shrink-0 text-emerald-500" />
                  <span>Instant skill gap detection</span>
                </li>
              </ul>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  );
}
