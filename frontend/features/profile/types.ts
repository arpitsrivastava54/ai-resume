export type CandidateProfileResponse = {
  id: string;
  candidate_id: string;
  source_resume_id: string | null;
  observed: Record<string, unknown>;
  provided_by_user: Record<string, unknown>;
  profile: {
    candidate_id: string;
    source_resume_id: string | null;
    identity?: {
      name?: string | null;
      email?: string | null;
      phone?: string | null;
    };
    professional_summary?: string | null;
    experience?: Array<{
      company?: string | null;
      title?: string | null;
      start_date?: string | null;
      end_date?: string | null;
      current?: boolean;
      description?: string | null;
    }>;
    skills?: string[];
    projects?: Array<{
      name?: string | null;
      description?: string | null;
      technologies?: string[];
    }>;
    education?: Array<{
      institution?: string | null;
      degree?: string | null;
      field_of_study?: string | null;
    }>;
    achievements?: Array<{ title?: string | null; description?: string | null }>;
    certifications?: Array<{ name?: string | null; issuer?: string | null }>;
    preferences?: Record<string, unknown>;
  };
  profile_version: string;
  created_at: string;
  updated_at: string;
};
