import { apiClient } from "@/lib/api/client";
import type {
  JobCreatePayload,
  JobListResponse,
  JobResponse,
} from "@/features/jobs/types";

export async function createJob(payload: JobCreatePayload) {
  const { data } = await apiClient.post<JobResponse>("/jobs", payload);
  return data;
}

export async function listMyJobs() {
  const { data } = await apiClient.get<JobListResponse>("/jobs");
  return data;
}

export async function getJob(jobId: string) {
  const { data } = await apiClient.get<JobResponse>(`/jobs/${jobId}`);
  return data;
}

export async function reprocessJob(jobId: string) {
  const { data } = await apiClient.post<JobResponse>(
    `/jobs/${jobId}/reprocess`,
  );
  return data;
}
