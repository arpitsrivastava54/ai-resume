import { Suspense } from "react";

import { AppHeader } from "@/components/shared/app-header";
import { AppSidebar } from "@/components/shared/app-sidebar";
import { Skeleton } from "@/components/ui/skeleton";

function HeaderFallback() {
  return (
    <div className="flex h-16 items-center justify-end px-8">
      <Skeleton className="h-9 w-44 rounded-full" />
    </div>
  );
}

export default function AuthenticatedLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex min-h-screen bg-background">
      <div className="hidden lg:sticky lg:top-0 lg:block lg:h-screen">
        <AppSidebar />
      </div>

      <div className="relative flex min-w-0 flex-1 flex-col overflow-x-hidden">
        {/* Atmospheric sky-blue mountain backdrop matching the reference UI */}
        <div
          className="pointer-events-none absolute top-0 right-0 left-0 h-64 overflow-hidden"
          aria-hidden
        >
          <div className="absolute inset-0 bg-gradient-to-b from-blue-50/80 via-sky-50/30 to-transparent" />
          <svg
            viewBox="0 0 800 220"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            className="absolute top-0 right-0 h-56 w-[620px] opacity-75"
            preserveAspectRatio="xMaxYMin slice"
          >
            <defs>
              <linearGradient id="bg-peak-1" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#BFDBFE" stopOpacity="0.65" />
                <stop offset="100%" stopColor="#EFF6FF" stopOpacity="0" />
              </linearGradient>
              <linearGradient id="bg-peak-2" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#93C5FD" stopOpacity="0.45" />
                <stop offset="100%" stopColor="#F5F8FD" stopOpacity="0" />
              </linearGradient>
            </defs>
            <path
              d="M220 220 L420 115 L520 155 L645 62 L800 185 L800 220 Z"
              fill="url(#bg-peak-1)"
            />
            <path
              d="M360 220 L540 120 L620 150 L700 88 L800 165 L800 220 Z"
              fill="url(#bg-peak-2)"
            />
            <path
              d="M555 210 Q610 155 635 125 T645 62"
              stroke="#FFFFFF"
              strokeWidth="4"
              strokeLinecap="round"
              strokeOpacity="0.6"
            />
            <line
              x1="645"
              y1="62"
              x2="645"
              y2="36"
              stroke="#3B82F6"
              strokeWidth="2"
              strokeOpacity="0.7"
            />
            <path
              d="M645 36 L665 43 L645 50 Z"
              fill="#3B82F6"
              fillOpacity="0.7"
            />
          </svg>
        </div>

        <Suspense fallback={<HeaderFallback />}>
          <AppHeader />
        </Suspense>

        <main className="relative z-10 mx-auto w-full max-w-[1220px] flex-1 px-4 pb-10 sm:px-6 lg:px-8">
          <Suspense fallback={<Skeleton className="h-72 w-full rounded-2xl" />}>
            {children}
          </Suspense>
        </main>
      </div>
    </div>
  );
}
