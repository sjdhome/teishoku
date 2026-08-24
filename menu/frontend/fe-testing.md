---
id: fe-testing
status: active
decided: 2026-08-24
requires: [fe-build, fe-language]
forbids: []
---

## Decision

Use Vitest as the test runner for unit and component tests.

## Scope

Unit tests for logic and component tests via Testing Library. End-to-end browser testing is a separate decision (`fe-e2e`) — do not bend Vitest into an E2E harness. This decision fixes the runner; coverage expectations and test strategy stay with each project.

## Rationale

- Vitest runs TypeScript and ESM natively with zero transform configuration — the exact place where Jest setups chronically rot. Fast startup and watch mode keep the agent loop tight: write, run, fix, in seconds.
- It deliberately mirrors Jest's API (`describe` / `it` / `expect`, mock functions), so the largest pool of testing idiom in agent training data transfers directly, without Jest's config burden.
- First-class in the Vite ecosystem and healthy under independent maintenance, with jsdom / happy-dom environments and Testing Library integration covering React component tests in Next.js projects.

## Rejected

- **Jest** — the API standard, but ESM and TypeScript remain transform-configured afterthoughts; its API lives on in Vitest without that tax.
- **node:test** — dependency-free but bare: no watch UX, no jsdom environment story, weak mocking; the savings are spent immediately on assembly.
- **bun test** — fast, but couples testing to the Bun runtime this menu hasn't adopted (`fe-build`).
- **Mocha + chai + sinon** — assembly-required stack from a previous era.

## Implementation

- Dev dependencies: `vitest`, `@testing-library/react`, `@testing-library/user-event`, `jsdom` (plus `@vitejs/plugin-react` for component tests).
- `vitest.config.ts` at the project root; `environment: "jsdom"` for component tests (or per-file via `// @vitest-environment`), globals off — import `describe` / `it` / `expect` explicitly.
- Tests co-located with the code as `*.test.ts` / `*.test.tsx`; no parallel `__tests__` tree.
- Add scripts on top of the `fe-build` contract: `"test": "vitest run"`, `"test:watch": "vitest"`. CI runs `pnpm test`.
- Component tests assert through Testing Library queries (`getByRole` first); do not assert on implementation details or default to snapshot tests.
- Version pins at this menu version (minors and patches float; next majors enter only through a menu change with a Migrations entry): `vitest` 4, `@testing-library/react` 16, `@testing-library/user-event` 14, `jsdom` 30, `@vitejs/plugin-react` 6.

## Verification

- `pnpm test` exits 0 (also when no test files exist yet, via `--passWithNoTests` until the first test lands).
- `vitest.config.ts` exists and typechecks.
- `node -e "const M={vitest:4,'@testing-library/react':16,'@testing-library/user-event':14,jsdom:30,'@vitejs/plugin-react':6};for(const [p,m] of Object.entries(M))if(!require('./node_modules/'+p+'/package.json').version.startsWith(m+'.'))process.exit(1)"` exits 0 (pinned majors).
- `rg -n "\"jest\"|from ['\"]jest" package.json` returns nothing.

## Sunset

- The framework (`fe-framework`) ships a first-party test runner that covers component testing.
- Vitest maintenance stalls or a Vite-successor toolchain obsoletes it — re-evaluate alongside `fe-build`.
