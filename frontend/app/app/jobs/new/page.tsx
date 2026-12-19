import type { Metadata } from "next";

import { PasteJobForm } from "@/features/jobs/components/paste-job-form";

export const metadata: Metadata = { title: "Paste job" };

export default function PasteJobPage() {
  return <PasteJobForm />;
}
