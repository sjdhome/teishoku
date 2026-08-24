---
id: fe-data
status: active
decided: 2026-08-24
requires: [fe-framework, fe-schema]
forbids: []
---

## Decision

HTTP requests go through ky; client-side server-state lives in SWR. No separate client state library — local UI state uses React built-ins.

## Scope

Covers how data moves between server and client, and how server data is cached on the client. Server Components load data directly (database or service layer for own data, ky for external APIs) — they do not round-trip through the app's own route handlers. SWR is for Client Components whose data must revalidate, live-update, or mutate from the client. Form-specific state is `fe-forms` (planned).

## Rationale

- Raw `fetch` has two chronic footguns that every call site must re-solve: non-2xx responses resolve successfully, and there are no timeouts or retries. ky is a thin wrapper over fetch that fixes exactly these (throws `HTTPError`, sane timeout, retry with backoff, hooks) without inventing a parallel HTTP idiom — it works identically in Server Components, route handlers, and the browser.
- SWR's stale-while-revalidate model gives caching, request dedup, and focus revalidation with an API small enough (`useSWR`, `mutate`) that agents use it correctly on the first try. It is maintained by Vercel and tracks Next.js releases.
- One instance, one fetcher: centralizing the HTTP client and the SWR fetcher means auth, error shaping, and schema parsing (`fe-schema`) are implemented once, not re-decided per call site.

## Rejected

- **axios** — XHR-era design, interceptor complexity, larger footprint; nothing it does that ky + fetch doesn't.
- **Raw fetch everywhere** — every call site re-implements error, timeout, and JSON handling; agents reliably forget `res.ok`.
- **TanStack Query** — more powerful (mutation orchestration, offline, infinite queries) but a much larger API surface; SWR covers this menu's needs. Re-evaluate if mutation complexity outgrows SWR.
- **Redux / RTK Query, Zustand, Jotai as data layer** — server-state-in-client-store is the pattern SWR exists to replace; and no project on this menu has demonstrated client state complex enough to outgrow React built-ins.
- **Apollo** — GraphQL infrastructure without a GraphQL decision.

## Implementation

- Create one ky instance in `lib/api.ts` (`ky.create` with `prefixUrl`, `timeout`, `retry`); every request in the app imports it. No bare `fetch()` outside this module.
- Define one SWR fetcher that calls the ky instance and parses the response with the boundary's Zod schema, so hook consumers receive typed, validated data.
- SWR keys are the request path (plus serialized params); no invented key naming scheme.
- Mutations: call the Server Action or route handler, then reconcile with `mutate` (targeted revalidation; optimistic update only where UX demands it).
- Local UI state (open/closed, selection, drafts): `useState` / `useReducer` / context. Introducing a client state library requires superseding this decision, not a quiet `pnpm add`.
- Version pins at this menu version (minors and patches float; next majors enter only through a menu change with a Migrations entry): `ky` 2, `swr` 2.

## Verification

- `rg -n "axios|zustand|jotai|@reduxjs" package.json` returns nothing.
- `node -e "const M={ky:2,swr:2};for(const [p,m] of Object.entries(M))if(!require('./node_modules/'+p+'/package.json').version.startsWith(m+'.'))process.exit(1)"` exits 0 (pinned majors).
- `rg -n "fetch\(" --glob '*.ts' --glob '*.tsx'` — hits only in `lib/api.ts` (and framework-generated code).
- `pnpm build` completes; pages consuming SWR hooks render without hydration errors.

## Sunset

- React's first-party data primitives (`use`, cache) plus Next.js grow to cover client revalidation and mutation, making SWR redundant.
- Mutation orchestration needs (offline queueing, dependent invalidation graphs) outgrow SWR — re-evaluate TanStack Query with a Migrations entry.
- ky stops tracking the platform's fetch evolution.
