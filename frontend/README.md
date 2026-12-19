# Pathline Frontend

Next.js App Router UI for the AI Resume Screening & Job Recommendation (Phase 1) backend.

## Docs
Read these before coding:
- [`docs/project-requirement.md`](docs/project-requirement.md)
- [`docs/code-guide.md`](docs/code-guide.md)
- [`docs/design-spec.md`](docs/design-spec.md)
- [`docs/api-contract.md`](docs/api-contract.md)

## Setup
```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Backend must be running at `NEXT_PUBLIC_API_BASE_URL` (default `http://localhost:8000/api/v1`). Resume/job pipelines need Celery + Redis + Postgres (pgvector).

## Scripts
- `npm run dev` — development
- `npm run build` — production build
- `npm run start` — serve build
- `npm run lint` — ESLint

## Stack
Next.js 16, React 19, Tailwind 4, shadcn/ui, TanStack Query, Zustand, Axios, RHF + Zod.
