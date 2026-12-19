import type { Metadata } from "next";

import { RecommendationsFeed } from "@/features/recommendations/components/recommendations-feed";

export const metadata: Metadata = { title: "Recommendations" };

export default function RecommendationsPage() {
  return <RecommendationsFeed />;
}
