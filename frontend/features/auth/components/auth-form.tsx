"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { BrandMark } from "@/components/shared/brand-mark";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  loginCandidate,
  registerCandidate,
} from "@/features/auth/services/auth-service";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/stores/auth-store";

const loginSchema = z.object({
  email: z.email("Enter a valid email"),
  password: z.string().min(1, "Password is required"),
});

const signupSchema = z.object({
  full_name: z.string().min(1, "Full name is required").max(255),
  email: z.email("Enter a valid email"),
  password: z.string().min(8, "Password must be at least 8 characters").max(72),
});

type Mode = "login" | "signup";

export function AuthForm({ initialMode = "signup" }: { initialMode?: Mode }) {
  const [mode, setMode] = useState<Mode>(initialMode);
  const [formError, setFormError] = useState<string | null>(null);
  const setAuth = useAuthStore((s) => s.setAuth);
  const router = useRouter();
  const searchParams = useSearchParams();
  const next = searchParams.get("next");

  const loginForm = useForm<z.infer<typeof loginSchema>>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const signupForm = useForm<z.infer<typeof signupSchema>>({
    resolver: zodResolver(signupSchema),
    defaultValues: { full_name: "", email: "", password: "" },
  });

  async function onLogin(values: z.infer<typeof loginSchema>) {
    setFormError(null);
    try {
      const res = await loginCandidate(values);
      setAuth(res.access_token, res.candidate);
      toast.success("Welcome back");
      router.replace(next || ROUTES.appHome);
    } catch (err) {
      const message =
        err instanceof ApiError ? err.message : "Unable to log in";
      setFormError(message);
    }
  }

  async function onSignup(values: z.infer<typeof signupSchema>) {
    setFormError(null);
    try {
      const res = await registerCandidate(values);
      setAuth(res.access_token, res.candidate);
      toast.success("Account created");
      const needsOnboarding = !res.candidate.target_role;
      router.replace(
        needsOnboarding ? ROUTES.onboardingPreferences : ROUTES.appHome,
      );
    } catch (err) {
      const message =
        err instanceof ApiError ? err.message : "Unable to create account";
      setFormError(message);
    }
  }

  return (
    <div className="relative flex min-h-screen flex-col items-center justify-center bg-background px-4 py-12">
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(37,99,235,0.08),_transparent_55%)]"
      />
      <div className="relative z-10 flex w-full max-w-md flex-col gap-6">
        <header className="flex flex-col items-center gap-2.5 text-center">
          <BrandMark />
          <p className="max-w-sm text-sm text-pretty text-slate-600">
            Your AI career copilot — analyze your resume, discover matching
            jobs, and grow your career.
          </p>
        </header>

        <Card className="cm-card">
          <CardContent className="flex flex-col gap-6 pt-6">
            <div
              className="grid grid-cols-2 gap-1 rounded-xl bg-slate-100 p-1"
              role="tablist"
              aria-label="Authentication mode"
            >
              <button
                type="button"
                role="tab"
                aria-selected={mode === "signup"}
                className={cn(
                  "rounded-lg px-3 py-2 text-sm font-semibold transition-all",
                  mode === "signup"
                    ? "bg-white text-slate-900 shadow-xs"
                    : "text-slate-500 hover:text-slate-900",
                )}
                onClick={() => {
                  setMode("signup");
                  setFormError(null);
                }}
              >
                Create account
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={mode === "login"}
                className={cn(
                  "rounded-lg px-3 py-2 text-sm font-semibold transition-all",
                  mode === "login"
                    ? "bg-white text-slate-900 shadow-xs"
                    : "text-slate-500 hover:text-slate-900",
                )}
                onClick={() => {
                  setMode("login");
                  setFormError(null);
                }}
              >
                Log in
              </button>
            </div>

            {formError ? (
              <div
                role="alert"
                className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive"
              >
                {formError}
              </div>
            ) : null}

            {mode === "signup" ? (
              <form
                className="flex flex-col gap-4"
                onSubmit={signupForm.handleSubmit(onSignup)}
              >
                <div className="space-y-2">
                  <Label htmlFor="signup-name">Full name</Label>
                  <Input
                    id="signup-name"
                    placeholder="Arpit Mehta"
                    {...signupForm.register("full_name")}
                  />
                  {signupForm.formState.errors.full_name ? (
                    <p className="text-destructive text-xs">
                      {signupForm.formState.errors.full_name.message}
                    </p>
                  ) : null}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="signup-email">Email address</Label>
                  <Input
                    id="signup-email"
                    type="email"
                    autoComplete="email"
                    placeholder="you@example.com"
                    {...signupForm.register("email")}
                  />
                  {signupForm.formState.errors.email ? (
                    <p className="text-destructive text-xs">
                      {signupForm.formState.errors.email.message}
                    </p>
                  ) : null}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="signup-password">Password</Label>
                  <Input
                    id="signup-password"
                    type="password"
                    autoComplete="new-password"
                    placeholder="At least 8 characters"
                    {...signupForm.register("password")}
                  />
                  {signupForm.formState.errors.password ? (
                    <p className="text-destructive text-xs">
                      {signupForm.formState.errors.password.message}
                    </p>
                  ) : null}
                </div>
                <Button
                  type="submit"
                  size="lg"
                  className="w-full"
                  disabled={signupForm.formState.isSubmitting}
                >
                  {signupForm.formState.isSubmitting
                    ? "Creating…"
                    : "Create account"}
                </Button>
              </form>
            ) : (
              <form
                className="flex flex-col gap-4"
                onSubmit={loginForm.handleSubmit(onLogin)}
              >
                <div className="space-y-2">
                  <Label htmlFor="login-email">Email address</Label>
                  <Input
                    id="login-email"
                    type="email"
                    autoComplete="email"
                    placeholder="you@example.com"
                    {...loginForm.register("email")}
                  />
                  {loginForm.formState.errors.email ? (
                    <p className="text-destructive text-xs">
                      {loginForm.formState.errors.email.message}
                    </p>
                  ) : null}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="login-password">Password</Label>
                  <Input
                    id="login-password"
                    type="password"
                    autoComplete="current-password"
                    placeholder="Enter your password"
                    {...loginForm.register("password")}
                  />
                  {loginForm.formState.errors.password ? (
                    <p className="text-destructive text-xs">
                      {loginForm.formState.errors.password.message}
                    </p>
                  ) : null}
                </div>
                <Button
                  type="submit"
                  size="lg"
                  className="w-full"
                  disabled={loginForm.formState.isSubmitting}
                >
                  {loginForm.formState.isSubmitting ? "Signing in…" : "Log in"}
                </Button>
              </form>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
