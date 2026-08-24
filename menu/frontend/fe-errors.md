---
id: fe-errors
status: active
decided: 2026-08-24
requires: [fe-framework, fe-schema]
forbids: []
---

## Decision

Error handling uses the framework's built-in conventions (`error.tsx` boundaries, `global-error.tsx`, `not-found.tsx`); error reporting uses Sentry via `@sentry/nextjs`.

## Scope

Two halves of one contract: how errors are contained and rendered (handling), and how production errors reach the maintainer (reporting). Logging of non-error telemetry and product analytics are out of scope.

## Rationale

- Expected failures are values, not exceptions: `safeParse` results (`fe-schema`) and typed error results from actions keep the anticipated cases in the type system. Exceptions are reserved for bugs — which is exactly what makes an exception report from production a real signal instead of noise.
- The framework already provides the containment layer: an `error.tsx` boundary turns a render crash into a scoped fallback instead of a blank page, with zero library code. Rebuilding boundaries by hand is agent-attractive busywork.
- For a solo maintainer, the report channel is the QA team. Unreported production errors simply do not exist until a user churns. Sentry is the ecosystem default with a first-party Next.js SDK covering server, client, and edge, plus source maps and release tagging — the setup cost is one wizard run.

## Rejected

- **No reporting / console-only** — production errors become invisible; unacceptable for unattended deployments.
- **Homegrown report endpoint** — rebuilding grouping, source maps, deduplication, and alerting; the undifferentiated heavy lifting Sentry exists to sell.
- **LogRocket / FullStory** — session replay products with heavier payloads and privacy surface; more than the job needs.
- **Rollbar / Bugsnag** — competent, but without Sentry's depth of Next.js integration or ecosystem gravity.
- **Self-hosted Sentry** — real ops burden for a solo maintainer; revisit only if cost or data-residency forces it.

## Implementation

- Install with the wizard: `pnpm dlx @sentry/wizard@latest -i nextjs`; commit the generated config and instrumentation files. The DSN comes from the environment via the `fe-schema` env module.
- Version pin: `@sentry/nextjs` 10 (minors and patches float; the next major enters only through a menu change with a Migrations entry). If the wizard installs a newer major, realign with `pnpm add @sentry/nextjs@10`.
- Reporting is enabled only in production builds; development errors stay local. Start with conservative sampling (errors 100%, `tracesSampleRate` low) and change it deliberately, not reactively.
- Place `error.tsx` at the segment level where a scoped fallback makes sense (usually per route group) plus a root `global-error.tsx`. Fallback UI shows a generic message and the error digest/event id — never raw messages or stacks.
- Expected failures (invalid input, not-found, permission denied) return typed results or trigger `notFound()` / `redirect()`; do not throw-and-catch as control flow, and do not report them to Sentry.
- Do not blanket-wrap code in `try`/`catch` that only logs and continues — swallowing is worse than crashing into a boundary that reports.

## Verification

- `pnpm build` succeeds with the Sentry config in place.
- `node -e "process.exit(require('./node_modules/@sentry/nextjs/package.json').version.startsWith('10.')?0:1)"` exits 0 (pinned major).
- A deliberately thrown error in a test route renders the nearest `error.tsx` fallback and, in a production build, arrives as a Sentry event with readable (source-mapped) frames.
- `rg -n "catch" --glob '*.ts' --glob '*.tsx'` — no catch block that swallows (logs without rethrow, result, or report).

## Sunset

- Sentry pricing or telemetry policy turns hostile at this scale — re-evaluate self-hosting or an alternative backend for the same SDK surface.
- The framework or platform gains built-in error reporting good enough to retire the SDK.
