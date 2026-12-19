"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BriefcaseBusiness,
  FileCheck2,
  Home,
  PlusSquare,
  User,
} from "lucide-react";

import { BrandMark } from "@/components/shared/brand-mark";
import { ROUTES } from "@/lib/routes";
import { cn } from "@/lib/utils";

export const SIDEBAR_NAV = [
  {
    href: ROUTES.appHome,
    label: "Home",
    icon: Home,
    match: (path: string) => path === ROUTES.appHome,
  },
  {
    href: ROUTES.profile,
    label: "Profile",
    icon: User,
    match: (path: string) => path.startsWith(ROUTES.profile),
  },
  {
    href: ROUTES.resumeScore,
    label: "Resume Score",
    icon: FileCheck2,
    match: (path: string) => path.startsWith("/app/resume"),
  },
  {
    href: ROUTES.recommendations,
    label: "Job Recommendations",
    icon: BriefcaseBusiness,
    match: (path: string) => path.startsWith(ROUTES.recommendations),
  },
  {
    href: ROUTES.jobNew,
    label: "Add Job (Paste JD)",
    icon: PlusSquare,
    match: (path: string) => path.startsWith(ROUTES.jobs),
  },
];

export function SidebarMountainIllustration() {
  return (
    <div className="relative mt-auto overflow-hidden px-5 pt-6 pb-5">
      <p className="relative z-10 text-sm font-semibold leading-snug text-slate-700">
        Find jobs that
        <br />
        truly fit you.
      </p>
      <svg
        viewBox="0 0 240 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="mt-2 w-full opacity-90"
        aria-hidden
      >
        <defs>
          <linearGradient id="cm-mtn-1" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#93C5FD" stopOpacity="0.55" />
            <stop offset="100%" stopColor="#DBEAFE" stopOpacity="0.1" />
          </linearGradient>
          <linearGradient id="cm-mtn-2" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#60A5FA" stopOpacity="0.45" />
            <stop offset="100%" stopColor="#EFF6FF" stopOpacity="0.05" />
          </linearGradient>
        </defs>
        <path
          d="M0 118 L58 64 L104 92 L162 42 L240 105 L240 120 L0 120 Z"
          fill="url(#cm-mtn-1)"
        />
        <path
          d="M32 120 L110 56 L158 84 L196 46 L240 88 L240 120 Z"
          fill="url(#cm-mtn-2)"
        />
        <path
          d="M112 120 Q135 92 152 78 T162 42"
          stroke="#FFFFFF"
          strokeWidth="4"
          strokeLinecap="round"
          strokeOpacity="0.75"
        />
        <line
          x1="162"
          y1="42"
          x2="162"
          y2="20"
          stroke="#2563EB"
          strokeWidth="2"
        />
        <path d="M162 20 L178 26 L162 32 Z" fill="#2563EB" />
      </svg>
    </div>
  );
}

export function AppSidebar({ onNavigate }: { onNavigate?: () => void }) {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar">
      <div className="flex h-16 items-center px-5">
        <BrandMark href={ROUTES.appHome} size="sm" />
      </div>

      <nav className="flex flex-col gap-1.5 px-3 pt-3" aria-label="Main">
        {SIDEBAR_NAV.map((item) => {
          const active = item.match(pathname);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              className={cn(
                "group flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-[14px] font-medium transition-all",
                active
                  ? "bg-gradient-to-r from-blue-50 to-blue-50/40 font-semibold text-blue-700 shadow-[inset_0_0_0_1px_rgba(37,99,235,0.12)]"
                  : "text-slate-600 hover:bg-slate-50 hover:text-slate-900",
              )}
            >
              <span
                className={cn(
                  "flex size-7 items-center justify-center rounded-lg transition-colors",
                  active
                    ? "bg-blue-600 text-white shadow-xs"
                    : "text-slate-500 group-hover:text-slate-800",
                )}
              >
                <Icon className="size-4" aria-hidden />
              </span>
              <span className="truncate">{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <SidebarMountainIllustration />
    </aside>
  );
}
