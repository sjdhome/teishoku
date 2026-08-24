---
id: fe-framework
status: active
decided: 2026-08-24
requires: [fe-language, fe-build]
forbids: []
---

## Decision

Use Next.js with the App Router as the application framework, pinned at major version 16 for this menu version. React is implied and not a separate decision.

## Scope

The default for web applications: SaaS frontends, dashboards, anything with authentication, mutations, or server data. Also acceptable for mostly-static sites to avoid maintaining a second stack. Does not apply to non-web targets (CLI, native, browser extensions).

## Rationale

- One framework covers the whole surface a small team needs: server rendering, static generation, API route handlers, middleware, image and font optimization. No separate backend service is required to ship a complete product.
- Next.js is the highest-volume idiom in the React ecosystem, which makes it the framework coding agents get right most often. For a distribution whose consumers are agents, framework popularity is not a fashion signal — it is correctness infrastructure.
- Server Components by default keep client bundles small without per-page effort, and the mental model (server by default, opt into the client at interactive leaves) is enforceable by review and by grep.
- Deployment is flexible: first-class on Vercel, viable self-hosted via `next start` or the standalone output in a container.

## Rejected

- **Vite + React SPA (with React Router)** — pleasant tooling, but produces a client-only app that still needs a separate backend for anything real; two codebases where one suffices.
- **Remix / React Router v7 framework mode** — capable, but repeated re-branding and migration churn cost it ecosystem momentum; agent output quality is noticeably less reliable than for Next.js.
- **SvelteKit, Nuxt, SolidStart** — fine frameworks in their own ecosystems, but they abandon the React library pool and the largest share of agent training data.
- **Astro** — excellent for content-first static sites, wrong shape for application UIs with heavy interactivity and mutations.

## Implementation

- Scaffold with `pnpm create next-app` using TypeScript and the App Router. Accept the generated defaults unless a menu decision overrides them.
- App Router only. Do not create a `pages/` directory; do not use `getServerSideProps` / `getStaticProps` idioms from the Pages Router.
- Components are Server Components by default. Add `"use client"` only at interactive leaves (form inputs, stateful widgets), never at layout or page level without a stated reason.
- Data mutations go through Server Actions or route handlers under `app/api/`; do not introduce a separate API server.
- Follow the framework's file conventions (`layout.tsx`, `page.tsx`, `error.tsx`, `loading.tsx`, `not-found.tsx`) instead of hand-rolled equivalents.
- Next.js is pinned at major 16; minor and patch releases float within it. If the scaffolder installs a newer major, realign to the pinned one (`pnpm add next@16`). The next major is adopted only through a menu change with a Migrations entry, never ad hoc. React ships at the major the scaffolder installs alongside Next.js 16 — React 19 — and is not pinned separately.

## Verification

- `pnpm build` completes without errors.
- `node -e "const M={next:16,react:19};for(const [p,m] of Object.entries(M))if(!require('./node_modules/'+p+'/package.json').version.startsWith(m+'.'))process.exit(1)"` exits 0 (pinned majors).
- No `pages/` directory exists at the project or `src/` root.
- `rg -l '"use client"' app/ src/ 2>/dev/null` — each listed file is an interactive leaf, not a layout or page shell.

## Sunset

- The App Router is deprecated or replaced by a successor routing model.
- React's direction diverges from Next.js (or Vercel stewardship becomes a practical lock-in problem) badly enough that the ecosystem visibly migrates elsewhere.
- The product surface shrinks to pure static content, where a content-first generator would be materially cheaper.
- The pinned major (16) stops receiving security fixes while the ecosystem moves on — repin to the then-current major through a menu change with a Migrations entry.
