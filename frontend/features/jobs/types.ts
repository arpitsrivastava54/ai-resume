export type JobStatus = "pending" | "processing" | "ready" | "failed";

export type JobResponse = {
  id: string;
  created_by: string | null;
  raw_description: string;
  title_hint: string | null;
  company_hint: string | null;
  source: string;
  source_job_id: string | null;
  job_url: string | null;
  status: JobStatus;
  error_message: string | null;
  profile?: {
    id: string;
    job_id: string;
    data: {
      job_information?: {
        title?: string | null;
        company?: string | null;
        work_mode?: string | null;
        location?: {
          city?: string | null;
          state?: string | null;
          country?: string | null;
        } | null;
      };
      professional_requirements?: {
        required_skills?: string[];
        preferred_skills?: string[];
      };
      responsibilities?: string[];
      domains?: string[];
    };
  } | null;
  created_at: string;
  updated_at: string;
};

export type JobListResponse = {
  items: JobResponse[];
  total: number;
};

export type JobCreatePayload = {
  raw_description: string;
  title_hint?: string;
  company_hint?: string;
  job_url?: string;
};
