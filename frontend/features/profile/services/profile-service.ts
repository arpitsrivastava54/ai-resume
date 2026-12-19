import { apiClient } from "@/lib/api/client";
import type { CandidateProfileResponse } from "@/features/profile/types";

export async function getMyProfile() {
  const { data } = await apiClient.get<CandidateProfileResponse>(
    "/candidates/me/profile",
  );
  return data;
}

export async function rebuildMyProfile() {
  const { data } = await apiClient.post<CandidateProfileResponse>(
    "/candidates/me/profile/rebuild",
  );
  return data;
}
