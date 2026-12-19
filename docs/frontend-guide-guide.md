# Frontend Project — Setup & Structure Guide

> **Purpose:** This document defines the **mandatory project structure, documentation standards, and workspace conventions** that every team member must follow when working on any frontend project. It is **tech-stack agnostic** — the internal app structure varies by framework (React, Next.js, etc.), but the top-level layout, docs, and conventions remain the same across all projects.

---

## Table of Contents

1. [Top-Level Project Structure](#1-top-level-project-structure)
2. [The `docs/` Folder](#2-the-docs-folder)
3. [Environment Variables](#3-environment-variables)
4. [Asset Management](#4-asset-management)
5. [The App Source — Tech-Specific Guide](#5-the-app-source--tech-specific-guide)
6. [Available Tech-Stack Guides](#6-available-tech-stack-guides)
7. [Onboarding Checklist](#7-onboarding-checklist)

---

## 1. Top-Level Project Structure

Every frontend project **must** follow this root-level layout, regardless of the framework used:

```
frontend/
├── src/ (or app/)          # Application source code (structure depends on tech stack)
├── public/                 # Static assets served as-is (favicons, robots.txt, og-images)
├── docs/                   # Project documentation (requirements, coding guide, design specs)
│   ├── project-requirement.md   # Full project requirements, screens, user flows
│   ├── code-guide.md           # Coding standards (copied from frontend-guide templates)
│   └── design-spec.md          # Design system references, Figma links, spacing/color tokens
├── .env                    # Environment variables — local only, NEVER pushed to git
├── .env.example            # Placeholder env file — committed to repo with all required keys
├── .gitignore              # Must include: .env, node_modules/, .next/, dist/, etc.
├── package.json
├── tsconfig.json
└── README.md               # Project setup instructions, how to run, how to contribute
```

### Rules

- This structure is **non-negotiable** — every frontend repo must have these files/folders at the root.
- The source folder (`src/` or `app/`) and its internal structure depends on the framework. Refer to the appropriate [tech-specific coding guide](#6-available-tech-stack-guides).
- Static assets (favicon, og-image, robots.txt) go in `public/`. Application assets (icons, illustrations used in components) go inside the source folder as defined by the tech-specific guide.
- Config files (`tsconfig.json`, `tailwind.config.ts`, `next.config.ts`, `vite.config.ts`, etc.) stay at root level.

---

## 2. The `docs/` Folder

The `docs/` folder is **mandatory** in every frontend project. You **must create this folder** in your project root and populate it with the files listed below. It serves as the single source of truth for project context and coding standards — both for **human developers** and **AI coding agents**.

> **Why:** When a teammate (or an AI agent) opens your project, the `docs/` folder is the first thing they read. If it's missing or incomplete, expect inconsistent UI, wrong component patterns, repeated questions, and wasted time.

### Required Files — You Must Create These

| File | What to Put in It |
|------|-------------------|
| `project-requirement.md` | Complete project requirements — screens, user flows, features, page-level specs, API endpoints consumed, auth flows, role-based access rules, and any domain context. **Write this before writing any code.** This is the **what** — what the project does and what needs to be built. |
| `code-guide.md` | **Copy the appropriate tech-stack guide** from this templates repo (see [Section 6](#6-available-tech-stack-guides)) and place it here. If your project has additional conventions beyond the base guide, append them at the end. This is the **how** — how the code must be written. |

### Optional Files (Add as Needed)

| File | Purpose |
|------|---------|
| `design-spec.md` | Design system references — Figma links, color tokens, typography scale, spacing system, breakpoints, component design specs |
| `api-contract.md` | API contract documentation — endpoints consumed, request/response shapes, auth headers, error codes expected from the backend |
| `architecture.md` | High-level architecture decisions — state management approach, data fetching strategy, routing design, third-party integrations |
| `changelog.md` | Manual changelog for tracking major releases and breaking changes |

### How to Set Up `docs/` in Your Project

1. Create a `docs/` folder in your frontend root.
2. Write `project-requirement.md` — define every screen, flow, and feature the project needs.
3. Go to the [available tech-stack guides](#6-available-tech-stack-guides) table, find the guide for your stack, **copy the entire file**, and save it as `docs/code-guide.md` in your project.
4. If your project has extra conventions (e.g., specific component naming rules, custom hook patterns, design tokens), append them at the end of `code-guide.md`.
5. Add `design-spec.md` with Figma links, color tokens, and spacing rules if a design system exists.
6. Add `api-contract.md` if the project consumes backend APIs — document every endpoint, request shape, and response shape.

### Rules

- Keep docs **up to date** — outdated docs are worse than no docs.
- When working with AI coding agents, point them to the `docs/` folder for context. The more complete these docs are, the better and more consistent the AI's output will be.
- Every PR that changes screens, adds pages/components, or modifies patterns should update the relevant doc file.

### Why This Matters

```
Without docs/                         With docs/
─────────────                         ──────────
❌ Agent guesses component patterns    ✅ Agent follows exact patterns
❌ Every dev picks a different state   ✅ Uniform state management
   management approach
❌ Inconsistent styling & spacing      ✅ Design tokens enforced
❌ Requirements live in Figma/Slack    ✅ Requirements are versioned & searchable
❌ New devs ask 100 questions          ✅ New devs read docs and ship
```

---

## 3. Environment Variables

### Rules

- **`.env`** (or `.env.local`) — Contains actual values for local development. **NEVER** commit this file to git.
- **`.env.example`** — Contains every environment variable the project needs, with **placeholder values**. This file **must** be committed to the repo.
- Every time a new env var is added, the corresponding placeholder **must** be added to `.env.example` in the same PR.
- Use descriptive placeholder values that explain what the variable expects.
- **Framework prefixes matter:**
  - **Next.js:** Public vars must be prefixed with `NEXT_PUBLIC_`. Server-only vars have no prefix.
  - **Vite (React):** Public vars must be prefixed with `VITE_`.
  - **Create React App:** Public vars must be prefixed with `REACT_APP_`.
- Never expose secrets (API keys with write access, admin tokens) in public/client-side env vars.

### `.env.example` Format (Next.js Example)

```env
# App
NODE_ENV=development
NEXT_PUBLIC_APP_URL=http://localhost:3000

# API
NEXT_PUBLIC_API_BASE_URL=http://localhost:5000/api

# Auth
NEXT_PUBLIC_AUTH_PROVIDER=your-auth-provider
AUTH_SECRET=your-auth-secret-here

# Analytics (client-side — safe to expose)
NEXT_PUBLIC_GA_TRACKING_ID=G-XXXXXXXXXX

# Third-party Services (server-side only — never expose to client)
STRIPE_SECRET_KEY=sk_test_your-stripe-key-here
SENDGRID_API_KEY=SG.your-sendgrid-key-here
```

### `.env.example` Format (Vite/React Example)

```env
# App
VITE_APP_URL=http://localhost:5173

# API
VITE_API_BASE_URL=http://localhost:5000/api

# Auth
VITE_AUTH_PROVIDER=your-auth-provider

# Analytics
VITE_GA_TRACKING_ID=G-XXXXXXXXXX
```

### `.gitignore` Must Include

```gitignore
# Environment
.env
.env.local
.env.staging
.env.production

# Dependencies
node_modules/

# Build output
dist/
build/
.next/
out/

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Debug
*.log
npm-debug.log*

# Type generation
*.tsbuildinfo
```

---

## 4. Asset Management

### Static Assets (`public/`)

Files placed in `public/` are served as-is at the root URL. Use this for:

| Asset | Location | Example |
|-------|----------|---------|
| Favicon | `public/favicon.ico` | Browser tab icon |
| OG Image | `public/og-image.png` | Social media preview image |
| Robots | `public/robots.txt` | Search engine crawl rules |
| Sitemap | `public/sitemap.xml` | SEO sitemap |
| Static downloads | `public/files/` | PDFs, documents offered for download |

### Application Assets (Inside Source)

Assets used by components (icons, illustrations, images imported in code) live inside the source folder. The exact location depends on the tech-specific guide, but typically:

```
src/
├── assets/
│   ├── icons/          # SVG icons (prefer inline SVG components)
│   ├── images/         # PNG/JPG/WebP images used in components
│   └── fonts/          # Custom fonts (if not loaded via CDN)
```

### Rules

- **Optimize images** — use WebP/AVIF where possible, compress PNGs/JPGs.
- **Prefer SVG** for icons — easier to style, scale, and tree-shake.
- **Use Next.js `<Image />`** (or equivalent optimized image component) instead of raw `<img>` tags.
- **Never** store large assets (videos, high-res images) in the repo — use a CDN or external storage.
- **Naming:** Use kebab-case for all asset files (e.g., `user-avatar.svg`, `hero-banner.webp`).

---

## 5. The App Source — Tech-Specific Guide

The internal structure of your source folder (`src/` or `app/`) — folder layout, component patterns, state management, hooks, routing, styling approach — depends entirely on the framework. **Do not invent your own structure.**

**Read the coding standards guide for your stack** — it covers everything: folder structure, component patterns, state management, data fetching, custom hooks, styling, form handling, error boundaries, routing, testing, and more.

> Find your guide in [Section 6](#6-available-tech-stack-guides) below. That file is the single source of truth for how your source folder should be organized and how code should be written.

---

## 6. Available Tech-Stack Guides

| Tech Stack | Guide File | Status |
|------------|-----------|--------|
| **Next.js (App Router)** | `nextjs/code-guide.md` | ✅ Available |
| **React (Vite + React Router)** | `react/code-guide.md` | ✅ Available |
| **React Native** | — | 📋 Planned |

### Guide Summaries

#### Next.js (App Router) — `nextjs/code-guide.md`

Covers the full Next.js 14+ App Router stack with TypeScript. Key topics:

- **Feature-first folder structure** (`features/{feature}/components|hooks|services|stores|types/`)
- **Server vs Client Components** — Server Components by default, `"use client"` only when needed
- **Routing** — App Router file-based routing, layouts, route groups, and loading/error files
- **Route protection** — `middleware.ts` with JWT token verification
- **Data fetching** — TanStack Query for client-side server state; `fetch` in Server Components
- **Forms** — React Hook Form + Zod with `RHF*` wrapper components
- **State** — Zustand for global UI state only; TanStack Query for server data
- **API service layer** — Axios instance with interceptors; typed service files per domain
- **Environment** — `NEXT_PUBLIC_*` prefix; `ENV` config object with fail-fast validation (`requireEnv()`)
- **SEO** — `generateMetadata()` per route
- **Images & fonts** — `next/image` and `next/font`
- **Performance, accessibility, testing, linting, Git standards**

#### React + Vite (React Router v6) — `react/code-guide.md`

Covers the React + Vite + React Router v6 SPA stack with TypeScript. Shares most patterns with the Next.js guide but with these key differences:

- **Routing** — Declarative `createBrowserRouter` in `app/router.tsx`; all pages registered manually with `React.lazy`
- **Route protection** — `ProtectedLayout` / `PublicLayout` wrapper components (no middleware)
- **All rendering is client-side** — no Server Components; all data fetching via TanStack Query
- **Environment** — `VITE_*` prefix; `import.meta.env` wrapped in a typed `ENV` config object
- **Auth persistence** — Zustand `persist` middleware for token storage across page refreshes
- **URL state** — `useSearchParams` from `react-router-dom` for filters and pagination
- **Route path constants** — centralized `ROUTES` object in `config/routes.ts`
- **Images & fonts** — standard `<img loading="lazy">` + Fontsource packages for self-hosted fonts
- **Code splitting** — `React.lazy` + `Suspense` wrapping all page-level imports

> **Contributing:** When a new tech-stack guide is created, add it to this table and follow the same documentation depth as the existing guides. Each guide must cover: folder structure, component patterns, routing, route protection, state management, data fetching, forms, validation, error handling, environment config, performance, accessibility, testing, linting, and Git standards.

---

## 7. Onboarding Checklist

When a team member starts working on a frontend project, they should complete these steps:

### First-Time Setup

- [ ] Clone the repository
- [ ] Copy `.env.example` → `.env` (or `.env.local`) and fill in actual values
- [ ] Run `npm install` (or `yarn install` / `pnpm install`)
- [ ] Run `npm run dev` and verify the app loads at `localhost`
- [ ] Read `docs/project-requirement.md` to understand what the project does
- [ ] Read `docs/code-guide.md` to understand how to write code for this project
- [ ] Review `docs/design-spec.md` (if it exists) for design tokens, Figma links, and UI specs

### Before Every PR

- [ ] Code follows all patterns in `docs/code-guide.md`
- [ ] New env vars added to both `.env` and `.env.example`
- [ ] UI matches the design spec (Figma) — spacing, colors, typography, responsiveness
- [ ] No `console.log` left in committed code
- [ ] No hardcoded strings — use constants or i18n keys
- [ ] New pages/screens are responsive (mobile, tablet, desktop)
- [ ] `docs/project-requirement.md` updated if scope changed
- [ ] No secrets, `.env` files, or `node_modules/` in the commit
- [ ] Images are optimized (WebP/AVIF preferred, compressed)
- [ ] Accessibility basics checked (alt text, keyboard navigation, semantic HTML)

### Working with AI Agents

When using AI coding agents (Copilot, Cursor, etc.) on the project:

1. **Point the agent to `docs/`** — share `project-requirement.md`, `code-guide.md`, and `design-spec.md` as context.
2. **The more detailed the docs, the better the output** — AI agents produce consistent, on-pattern UI code when they have clear standards and design tokens.
3. **Share specific Figma screen references** in your prompt for pixel-accurate output.
4. **Always review AI output** against the coding guide and design spec before committing.

---

## Quick Reference — What Goes Where

| Item | Location | Git? |
|------|----------|------|
| Source code | `src/` or `app/` | ✅ Committed |
| Static assets | `public/` | ✅ Committed |
| Project requirements | `docs/project-requirement.md` | ✅ Committed |
| Coding standards | `docs/code-guide.md` | ✅ Committed |
| Design spec | `docs/design-spec.md` | ✅ Committed |
| API contract | `docs/api-contract.md` | ✅ Committed |
| Env placeholder | `.env.example` | ✅ Committed |
| Actual env values | `.env` / `.env.local` | ❌ **Never** committed |
| Dependencies | `node_modules/` | ❌ **Never** committed |
| Build output | `dist/` / `.next/` / `build/` | ❌ **Never** committed |