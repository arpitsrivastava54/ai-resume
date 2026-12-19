# Pathline — Frontend Code Guide (Next.js App Router)

Derived from the team frontend guide (Next.js App Router section) plus Pathline/shadcn conventions.

## Stack
- Next.js 16 App Router + TypeScript + Tailwind v4
- shadcn/ui (`components/ui`) — Base UI / nova primitives
- TanStack Query — server state
- Zustand (+ persist) — auth/token only
- React Hook Form + Zod — forms
- Axios — API client with Bearer interceptors

## Folder structure
```
app/                 # routes, layouts, loading/error only
components/ui/       # shadcn only
components/shared/   # cross-feature presentational
features/{domain}/   # components | hooks | services | types
lib/                 # env, api client, routes, utils
stores/              # zustand stores
docs/                # requirements & standards
```

## Rules
1. **Server Components by default.** Add `"use client"` only for interactivity, hooks, or browser APIs.
2. **Feature-first.** Domain logic lives in `features/{name}/`, not in page files.
3. **Pages are thin.** Compose feature components; no business logic in `page.tsx`.
4. **shadcn only in `components/ui`.** Do not hand-roll Button/Dialog/Card when shadcn exists.
5. **Pathline tokens.** Theme via CSS variables in `globals.css` — burgundy primary, ivory surfaces. No purple/neon.
6. **Server state = TanStack Query.** Do not duplicate API data in Zustand.
7. **Auth token = Zustand persist** (+ cookie mirror for middleware when needed).
8. **Forms = RHF + Zod.** Validate before submit; surface API errors inline + toast.
9. **Routes via `ROUTES` constants** in `lib/routes.ts` — no magic path strings.
10. **Env via `lib/env.ts`.** Fail fast if `NEXT_PUBLIC_API_BASE_URL` missing. Never put secrets in `NEXT_PUBLIC_*`.
11. **Images:** `next/image` when using remote/static assets.
12. **No `console.log` in commits.** No hardcoded copy that belongs in constants for repeated strings.
13. **Match Stitch layout intent** (spacing, hierarchy) — translate HTML → React; do not paste CDN Tailwind configs.
14. **Accessibility:** labels, focus rings, semantic headings, alt text.

## Data fetching
- Client screens: `useQuery` / `useMutation` calling `features/*/services`.
- Axios instance attaches `Authorization: Bearer <token>`.
- On 401: clear auth and redirect to `/login`.

## Route protection
- `middleware.ts` gates `/app/*` and `/onboarding/*` when no auth cookie/token.
- Public: `/`, `/login`, `/signup`.

## Naming
- Components: PascalCase
- Files: kebab-case for assets; match feature file names to purpose (`auth-service.ts`)
- Hooks: `useXxx`

## Git / PR
- Follow project-requirement when adding screens
- Update docs if routes or contracts change
- Keep `.env.local` out of git; update `.env.example`
