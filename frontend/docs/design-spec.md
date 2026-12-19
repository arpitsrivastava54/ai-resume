# Pathline — Design Spec

Source: `stitch_ai_resume_matcher_ux/pathline_design_system.md` + screen HTML folders.

## Brand
- Name: **Pathline**
- Personality: calm, editorial, evidence-based career coach

## Colors (map to shadcn CSS vars)
| Token | Hex | Role |
|-------|-----|------|
| primary | `#640023` | CTAs, brand |
| primary-container | `#881337` | hover/pressed |
| secondary | `#1F6C3A` | matched skills / success accent |
| background / surface | `#FBF9F9` | page canvas |
| surface-container-lowest | `#FFFFFF` | cards |
| outline-variant | `#DEBFC2` | hairline borders |
| success | `#0B6D36` | ready / match |
| warning | `#9B4500` | gaps / caution |
| error | `#BA1A1A` | errors |

## Typography
- Display / headlines: **STIX Two Text**
- Body / labels / UI: **PT Sans**
- Scores / mono: **Source Code Pro**

## Layout
- Desktop reading column: `max-w-4xl` / `max-w-5xl` shell
- Mobile: 16px horizontal padding, single column
- Radius: controls `8px`, cards `12px`, chips `6px` or pill
- No decorative drop shadows — tonal layering + hairline borders

## Stitch screen map
| Screen | Folder |
|--------|--------|
| Landing | `landing_desktop` / `landing_mobile` |
| Auth | `auth_sign_up_log_in_*` |
| Onboarding | `onboarding_preferences_*` |
| Home | `dashboard_home_*` |
| Upload | `resume_upload_*` |
| Profile | `candidate_profile_*` |
| Score | `resume_score_report_*` |
| Paste job | `paste_job_description_*` |
| Jobs list | `jobs_list_*` |
| Recs | `recommendations_feed_*` |
| Match detail | `job_match_detail_*` |
| Settings | `settings_*` |

## Icons
Prefer **lucide-react** (shadcn default). Stitch uses Material Symbols — map to closest Lucide icons.
