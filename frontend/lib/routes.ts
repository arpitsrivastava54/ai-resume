export const ROUTES = {
  home: "/",
  login: "/login",
  signup: "/signup",
  onboardingPreferences: "/onboarding/preferences",
  appHome: "/app/home",
  resumeUpload: "/app/resume/upload",
  resumeScore: "/app/resume/score",
  profile: "/app/profile",
  jobs: "/app/jobs",
  jobNew: "/app/jobs/new",
  jobDetail: (id: string) => `/app/jobs/${id}` as const,
  recommendations: "/app/recommendations",
  recommendationDetail: (jobId: string) =>
    `/app/recommendations/${jobId}` as const,
  settings: "/app/settings",
} as const;

export const AUTH_COOKIE = "pathline_token";
