import type { Metadata } from "next";

import { ResumeUploadPanel } from "@/features/resume/components/resume-upload-panel";

export const metadata: Metadata = { title: "Upload resume" };

export default function ResumeUploadPage() {
  return <ResumeUploadPanel />;
}
