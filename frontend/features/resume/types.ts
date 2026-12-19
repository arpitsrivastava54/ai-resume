export type ResumeStatus = "uploaded" | "processing" | "ready" | "failed";

export type MediaResponse = {
  id: string;
  uploaded_by: string | null;
  provider: string;
  original_filename: string;
  content_type: string;
  file_size_bytes: number;
  public_url: string;
  provider_key: string;
  created_at: string;
  updated_at: string;
};

export type ResumeResponse = {
  id: string;
  candidate_id: string;
  media_id: string;
  file_type: string;
  status: ResumeStatus;
  is_active: boolean;
  error_message: string | null;
  media: MediaResponse;
  created_at: string;
  updated_at: string;
};

export type ResumeListResponse = {
  items: ResumeResponse[];
  total: number;
};

export type ScoreDimension = {
  name: string;
  score: number;
  weight: number;
  weighted_score: number;
  evidence: string[];
};

export type ResumeScoreResponse = {
  id: string;
  candidate_id: string;
  source_resume_id: string | null;
  overall_score: number;
  breakdown: Record<string, ScoreDimension>;
  strengths: string[];
  weaknesses: string[];
  suggestions: string[];
  explanation: string | null;
  scoring_config_version: string;
  feature_version: string;
  created_at: string;
  updated_at: string;
};
