import { apiClient } from "@/lib/api/client";
import type {
  Candidate,
  CandidatePreferencesUpdate,
} from "@/features/candidate/types";

export async function getMe() {
  const { data } = await apiClient.get<Candidate>("/candidates/me");
  return data;
}

export async function updateMe(payload: CandidatePreferencesUpdate) {
  const { data } = await apiClient.patch<Candidate>("/candidates/me", payload);
  return data;
}
