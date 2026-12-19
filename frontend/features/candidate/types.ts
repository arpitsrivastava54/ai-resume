import type { Candidate } from "@/stores/auth-store";

export type CandidatePreferencesUpdate = {
  target_role?: string | null;
  experience_level?: "intern" | "entry" | "mid" | "senior" | "lead" | null;
  preferred_location?: string | null;
  work_mode?: "remote" | "hybrid" | "onsite" | null;
  bio?: string | null;
  full_name?: string | null;
};

export type { Candidate };
