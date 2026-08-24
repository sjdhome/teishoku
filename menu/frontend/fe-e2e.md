---
id: fe-e2e
status: active
decided: 2026-08-24
requires: [fe-build, fe-framework]
forbids: []
---

## Decision

Use Playwright for end-to-end browser tests.

## Scope

Full user journeys through a real browser against a production build: the critical paths whose breakage means the product is down (sign-in, the core CRUD loop, checkout-equivalents). Not a second home for logic tests — those stay in `fe-testing` — and not visual pixel regression, which is out of scope until a decision exists.

## Rationale

- Auto-waiting and web-first assertions eliminate the classic E2E flake class (sleeps and race-prone selectors) by construction — which matters doubly when agents write the tests, since flaky suites train everyone to ignore red.
- The trace viewer records a failure's full timeline (DOM snapshots, network, console) so a CI failure is debuggable after the fact without reproducing it locally — the difference between an E2E suite that gets maintained and one that gets deleted.
- One API drives Chromium, Firefox, and WebKit; the `webServer` config boots the app for the suite, so `pnpm test:e2e` is self-contained in CI. Actively maintained by Microsoft and now the ecosystem's default E2E idiom, with agent familiarity to match.

## Rejected

- **Cypress** — runs inside the browser, which brings architectural limits (multi-tab, multi-origin, iframes) and a business model that pulls toward its paid dashboard; the ecosystem has visibly migrated.
- **Selenium / WebDriver** — the compatibility king for grid farms, but legacy ergonomics and hand-rolled waiting for a solo-maintained suite.
- **Puppeteer** — a browser driver, not a test framework; you rebuild the runner, fixtures, and reporting.
- **Vitest browser mode** — component-level testing in a browser context, not user journeys across pages.

## Implementation

- `pnpm create playwright` scaffolds `@playwright/test` and `playwright.config.ts`; commit both.
- E2E tests live in `e2e/` as `*.spec.ts` — deliberately disjoint from `fe-testing`'s co-located `*.test.ts(x)` so the two runners never collect each other's files.
- Configure `webServer` to run the production build (`pnpm build` in CI beforehand; `command: "pnpm start"`), so tests exercise what ships, not the dev server.
- Add the script `"test:e2e": "playwright test"` on top of the `fe-build` contract; CI runs it after `pnpm test`. Enable `trace: "on-first-retry"`.
- Locate elements with user-facing locators (`getByRole`, `getByLabel`); CSS/XPath selectors and `waitForTimeout` are review-blocking.
- Keep the suite small and journey-shaped; anything assertable at component level belongs in `fe-testing`.
- Version pin: `@playwright/test` 1 (minors and patches float; the next major enters only through a menu change with a Migrations entry).

## Verification

- `pnpm test:e2e` exits 0 against a fresh production build.
- `node -e "process.exit(require('./node_modules/@playwright/test/package.json').version.startsWith('1.')?0:1)"` exits 0 (pinned major).
- `rg -n "waitForTimeout|page\.locator\(['\"]css=|xpath=" e2e/` returns nothing.
- `pnpm test` collects no files from `e2e/`, and `playwright test` collects no co-located `*.test.ts` files.

## Sunset

- The framework or platform ships a first-party journey-testing story that covers this need.
- Playwright maintenance stalls, or a successor makes trace-grade debuggability table stakes at lower cost.
