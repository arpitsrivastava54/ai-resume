import type { Metadata } from "next";

import { ResumeScoreView } from "@/features/resume/components/resume-score-view";

export const metadata: Metadata = { title: "Resume score" };

export default function ResumeScorePage() {
  return <ResumeScoreView />;
}
