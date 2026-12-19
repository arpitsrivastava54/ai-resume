# Pathline — Project Requirements (Phase 1 Frontend)

## Product
**Pathline** helps individual job seekers upload a resume, understand resume quality, paste job descriptions, and see ranked matches with explanations.

## In scope
- Auth (sign up / log in)
- Preferences onboarding
- Resume upload + processing states
- Candidate profile view
- Resume score report
- Paste / list jobs
- Recommendations feed + match detail
- Dashboard home, landing, settings

## Out of scope
- Recruiter portal, apply/tracking, interview pipeline
- External job-board scraping
- Resume tailoring studio

## User flows
1. Landing → Sign up / Log in
2. Onboarding preferences → Home
3. Upload resume → processing → Profile / Score
4. Paste JD → Jobs list → Recommendations → Match detail

## Screens & routes
| Screen | Route | Auth |
|--------|-------|------|
| Landing | `/` | Public |
| Login | `/login` | Public |
| Sign up | `/signup` | Public |
| Preferences | `/onboarding/preferences` | Auth |
| Home | `/app/home` | Auth |
| Resume upload | `/app/resume/upload` | Auth |
| Resume score | `/app/resume/score` | Auth |
| Profile | `/app/profile` | Auth |
| Jobs list | `/app/jobs` | Auth |
| Paste job | `/app/jobs/new` | Auth |
| Job detail | `/app/jobs/[jobId]` | Auth |
| Recommendations | `/app/recommendations` | Auth |
| Match detail | `/app/recommendations/[jobId]` | Auth |
| Settings | `/app/settings` | Auth |

## States every data screen must handle
- Empty (no resume / no jobs / no matches)
- Loading / skeleton
- Processing (pipeline in progress)
- Ready / success
- Error + retry

## Design source
Stitch HTML in `../stitch_ai_resume_matcher_ux/` + Pathline design system.
