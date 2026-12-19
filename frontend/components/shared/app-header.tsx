"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Bell,
  ChevronDown,
  FileUp,
  LogOut,
  Menu,
  Sparkles,
  User,
  X,
} from "lucide-react";

import { AppSidebar } from "@/components/shared/app-sidebar";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { ROUTES } from "@/lib/routes";
import { useAuthStore } from "@/stores/auth-store";

function getInitials(name?: string | null): string {
  if (!name) return "CM";
  const parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[0][0] ?? ""}${parts[parts.length - 1][0] ?? ""}`.toUpperCase();
}

export function AppHeader() {
  const router = useRouter();
  const candidate = useAuthStore((s) => s.candidate);
  const clearAuth = useAuthStore((s) => s.clearAuth);
  const [mobileOpen, setMobileOpen] = useState(false);

  function logout() {
    clearAuth();
    router.replace(ROUTES.login);
  }

  return (
    <>
      <header className="relative z-20 flex h-16 items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-3 lg:hidden">
          <Button
            variant="outline"
            size="icon"
            className="size-9 rounded-xl bg-white/90"
            onClick={() => setMobileOpen(true)}
            aria-label="Open navigation menu"
          >
            <Menu className="size-4" />
          </Button>
          <span className="text-base font-bold text-slate-900">
            CareerMatch <span className="text-primary">AI</span>
          </span>
        </div>

        <div className="hidden lg:block" />

        <div className="flex items-center gap-3">
          <DropdownMenu>
            <DropdownMenuTrigger
              aria-label="Notifications"
              className="relative inline-flex size-9 items-center justify-center rounded-full border border-slate-200/80 bg-white/90 text-slate-600 shadow-xs transition-colors hover:bg-white hover:text-slate-900"
            >
              <Bell className="size-4" />
              <span className="absolute top-1.5 right-2 size-2 rounded-full bg-blue-600 ring-2 ring-white" />
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-72 p-2">
              <div className="px-2 py-1.5">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                  Career Copilot Updates
                </p>
              </div>
              <DropdownMenuItem
                className="flex items-start gap-2.5 rounded-lg p-2.5"
                onClick={() => router.push(ROUTES.recommendations)}
              >
                <Sparkles className="mt-0.5 size-4 shrink-0 text-blue-600" />
                <div className="text-xs">
                  <p className="font-semibold text-slate-900">
                    AI Job Matching Ready
                  </p>
                  <p className="text-slate-500">
                    View your latest personalized job recommendations.
                  </p>
                </div>
              </DropdownMenuItem>
              <DropdownMenuItem
                className="flex items-start gap-2.5 rounded-lg p-2.5"
                onClick={() => router.push(ROUTES.resumeScore)}
              >
                <FileUp className="mt-0.5 size-4 shrink-0 text-emerald-600" />
                <div className="text-xs">
                  <p className="font-semibold text-slate-900">
                    Resume Score & Insights
                  </p>
                  <p className="text-slate-500">
                    Check your ATS breakdown and improvement plan.
                  </p>
                </div>
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>

          <DropdownMenu>
            <DropdownMenuTrigger className="inline-flex items-center gap-2.5 rounded-full border border-slate-200/80 bg-white/90 py-1 pr-3 pl-1.5 shadow-xs transition-colors hover:bg-white">
              <Avatar className="size-8">
                <AvatarFallback className="text-xs">
                  {getInitials(candidate?.full_name)}
                </AvatarFallback>
              </Avatar>
              <span className="hidden max-w-[150px] truncate text-sm font-semibold text-slate-800 sm:inline">
                {candidate?.full_name ?? "Candidate"}
              </span>
              <ChevronDown className="size-3.5 text-slate-400" />
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-52 p-1.5">
              <div className="px-2.5 py-1.5">
                <p className="truncate text-sm font-semibold text-slate-900">
                  {candidate?.full_name ?? "Candidate"}
                </p>
                <p className="truncate text-xs text-slate-500">
                  {candidate?.email ?? ""}
                </p>
              </div>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={() => router.push(ROUTES.profile)}>
                <User className="size-4 text-slate-500" />
                My Profile
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => router.push(ROUTES.resumeUpload)}>
                <FileUp className="size-4 text-slate-500" />
                Upload / Update Resume
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem
                onClick={logout}
                className="text-rose-600 focus:text-rose-600"
              >
                <LogOut className="size-4" />
                Log out
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </header>

      {mobileOpen ? (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/30 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative z-10 flex h-full w-64 flex-col bg-white shadow-xl">
            <button
              type="button"
              onClick={() => setMobileOpen(false)}
              className="absolute top-4 right-3 rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
              aria-label="Close navigation menu"
            >
              <X className="size-4" />
            </button>
            <AppSidebar onNavigate={() => setMobileOpen(false)} />
          </div>
        </div>
      ) : null}
    </>
  );
}
