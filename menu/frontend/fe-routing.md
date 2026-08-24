---
id: fe-routing
status: active
decided: 2026-08-24
requires: [fe-framework]
forbids: []
---

## Decision

Routing is the App Router's file-system routing. No third-party routing library, on the server or the client.

## Scope

All navigation, URL structure, and shareable UI state. This decision mostly forbids things: its value is preventing a second router or a URL-state library from creeping in next to the framework's own.

## Rationale

- `fe-framework` already bought a full router: layouts, nested routes, dynamic segments, streaming navigation, middleware. A second routing layer would duplicate the framework's core competency and fight its rendering model.
- The URL is the only state container that survives refresh, sharing, and the back button for free. Keeping shareable UI state (filters, pagination, tabs) in `searchParams` — with framework APIs, not a helper library — keeps that guarantee without another dependency to track.
- Fewer routing concepts means agent-generated navigation code has exactly one idiom to follow: file conventions plus `next/navigation`.

## Rejected

- **React Router / TanStack Router inside Next.js** — two routers in one app; they belong to the SPA architecture rejected in `fe-framework`.
- **nuqs (searchParams state library)** — polished, but a dependency for what `useSearchParams` plus a small handler covers; not worth a supply-chain entry.
- **Hash-based or in-memory client routing for sub-views** — breaks sharing, SSR, and the back button.

## Implementation

- Navigation uses `<Link>`; programmatic navigation uses `useRouter` from `next/navigation`. Never import from `next/router` (Pages Router API).
- URL structure follows file conventions: dynamic segments `[param]`, route groups `(group)` for organization without URL impact, `_private` folders for colocated non-route files. Parallel and intercepting routes only for a concrete need (modals over routes), not speculatively.
- Shareable UI state lives in `searchParams`, read via the page's `searchParams` prop (server) or `useSearchParams` (client); ephemeral state stays in component state per `fe-data`.
- Redirects and auth gating live in `middleware.ts` or route handlers, not in client-side effects.

## Verification

- `rg -n "react-router|@tanstack/react-router|nuqs" package.json` returns nothing.
- `rg -n "next/router" --glob '*.ts' --glob '*.tsx'` returns nothing.
- Filter/pagination UI state survives a page refresh via the URL.

## Sunset

- Bound to `fe-framework`: if the App Router is superseded, this decision is re-cut with it.
- Search-param state handling grows complex enough (typed serialization across many pages) that a helper library pays for itself — supersede the nuqs rejection explicitly.
