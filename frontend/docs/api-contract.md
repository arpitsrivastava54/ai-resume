# Pathline — API Contract (Phase 1 Backend)

Base URL: `NEXT_PUBLIC_API_BASE_URL` (e.g. `http://localhost:8000/api/v1`)  
Auth header: `Authorization: Bearer <access_token>`

## Auth
| Method | Path | Body | Response |
|--------|------|------|----------|
| POST | `/auth/register` | `{ email, password, full_name }` | `{ access_token, token_type, candidate }` |
| POST | `/auth/login` | `{ email, password }` | same |

## Candidate
| Method | Path | Notes |
|--------|------|-------|
| GET | `/candidates/me` | Current candidate |
| PATCH | `/candidates/me` | `{ target_role?, experience_level?, preferred_location?, work_mode?, bio?, full_name? }` |
| GET | `/candidates/me/profile` | Structured profile |
| POST | `/candidates/me/profile/rebuild` | Rebuild from active resume |
| GET | `/candidates/me/resume-score` | Score + breakdown |
| POST | `/candidates/me/resume-score/recompute` | Re-run scoring |
| GET | `/candidates/me/recommendations` | Ranked recs + explanations |
| POST | `/candidates/me/recommendations/recompute` | Rematch + explain |
| GET | `/candidates/me/recommendations/{job_id}` | Single recommendation |
| GET | `/candidates/me/matches` | Raw match features (debug/detail) |

`experience_level`: `intern` \| `entry` \| `mid` \| `senior` \| `lead`  
`work_mode`: `remote` \| `hybrid` \| `onsite`

## Media & resumes
| Method | Path | Notes |
|--------|------|-------|
| POST | `/media` | `multipart/form-data` file upload |
| POST | `/resumes` | Create resume from `media_id` |
| GET | `/resumes` | List resumes |
| GET | `/resumes/{id}` | Status: `uploaded` \| `processing` \| `ready` \| `failed` |
| POST | `/resumes/{id}/reprocess` | Retry pipeline |
| POST | `/resumes/{id}/activate` | Set active |

## Jobs
| Method | Path | Notes |
|--------|------|-------|
| POST | `/jobs` | `{ raw_description, title_hint?, company_hint?, job_url? }` |
| GET | `/jobs` | List (creator-scoped / recent) |
| GET | `/jobs/ready` | READY only |
| GET | `/jobs/{id}` | Job + optional profile |
| GET | `/jobs/{id}/profile` | Normalized profile |
| POST | `/jobs/{id}/reprocess` | Retry |

Status: `pending` \| `processing` \| `ready` \| `failed`

## Errors
Backend returns `{ code, message, details? }`. Map 401 → logout; 404 → empty/not-ready UI; 422 → field errors.
