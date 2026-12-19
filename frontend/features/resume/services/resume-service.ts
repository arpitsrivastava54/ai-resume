import { apiClient } from "@/lib/api/client";
import type {
  MediaResponse,
  ResumeListResponse,
  ResumeResponse,
  ResumeScoreResponse,
} from "@/features/resume/types";

export async function uploadMedia(file: File) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await apiClient.post<MediaResponse>("/media", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function createResume(mediaId: string, setAsActive = true) {
  const { data } = await apiClient.post<ResumeResponse>("/resumes", {
    media_id: mediaId,
    set_as_active: setAsActive,
  });
  return data;
}

export async function listResumes() {
  const { data } = await apiClient.get<ResumeListResponse>("/resumes");
  return data;
}

export async function getResume(resumeId: string) {
  const { data } = await apiClient.get<ResumeResponse>(`/resumes/${resumeId}`);
  return data;
}

export async function reprocessResume(resumeId: string) {
  const { data } = await apiClient.post<ResumeResponse>(
    `/resumes/${resumeId}/reprocess`,
  );
  return data;
}

export async function getResumeScore() {
  const { data } = await apiClient.get<ResumeScoreResponse>(
    "/candidates/me/resume-score",
  );
  return data;
}

export async function recomputeResumeScore() {
  const { data } = await apiClient.post<ResumeScoreResponse>(
    "/candidates/me/resume-score/recompute",
  );
  return data;
}
