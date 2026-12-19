import { apiClient } from "@/lib/api/client";
import type {
  RecommendationItem,
  RecommendationResult,
} from "@/features/recommendations/types";

export async function getRecommendations() {
  const { data } = await apiClient.get<RecommendationResult>(
    "/candidates/me/recommendations",
  );
  return data;
}

export async function recomputeRecommendations() {
  const { data } = await apiClient.post<RecommendationResult>(
    "/candidates/me/recommendations/recompute",
  );
  return data;
}

export async function getRecommendation(jobId: string) {
  const { data } = await apiClient.get<RecommendationItem>(
    `/candidates/me/recommendations/${jobId}`,
  );
  return data;
}
