export type RecommendationExplanation = {
  summary: string;
  strengths: string[];
  gaps: string[];
  suggestions: string[];
};

export type RecommendationItem = {
  job_id: string;
  rank: number;
  match_score: number;
  matched_skills: string[];
  missing_required_skills: string[];
  explanation: RecommendationExplanation | null;
};

export type RecommendationResult = {
  candidate_id: string;
  recommendations: RecommendationItem[];
};
