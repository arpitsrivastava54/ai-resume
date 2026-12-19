import type { Metadata } from "next";

import { DashboardHome } from "@/features/home/components/dashboard-home";

export const metadata: Metadata = { title: "Home" };

export default function AppHomePage() {
  return <DashboardHome />;
}
