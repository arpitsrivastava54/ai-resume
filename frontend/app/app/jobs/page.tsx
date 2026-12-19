import type { Metadata } from "next";

import { JobsList } from "@/features/jobs/components/jobs-list";

export const metadata: Metadata = { title: "Jobs" };

export default function JobsPage() {
  return <JobsList />;
}
