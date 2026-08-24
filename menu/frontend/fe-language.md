---
id: fe-language
status: active
decided: 2026-08-24
requires: []
forbids: []
---

## Decision

Use TypeScript for all frontend code, with `strict: true`. No plain JavaScript source files. TypeScript is pinned at major 5 at this menu version.

## Scope

Applies to every file that ships to or renders the frontend: application code, components, route handlers, configuration that tooling accepts in TypeScript, and test files. Does not cover one-off local scripts that never enter the repository.

## Rationale

- Static types are the cheapest continuous verification layer a project can buy. Every refactor, dependency upgrade, and agent-written change is checked against the whole codebase by `tsc` before anything runs.
- This matters even more when a coding agent does the writing: agents occasionally hallucinate APIs or drop a rename halfway. A strict compiler turns those from runtime surprises into build failures the agent can see and fix in the same session, without a human in the loop.
- TypeScript is the overwhelming default of the React ecosystem. Library typings, documentation, and agent training data all assume it; opting out means fighting the ecosystem for zero gain.
- Strictness is cheapest from day one. Retrofitting `strict: true` onto a loose codebase is a migration; starting strict is free.

## Rejected

- **Plain JavaScript + JSDoc types** — gets partial checking at the cost of a far worse authoring syntax, and falls apart on generics and complex inference. The supposed benefit (no build step) is void because the framework builds anyway.
- **Loose TypeScript (`strict: false`, liberal `any`)** — combines TypeScript's ceremony with JavaScript's guarantees. The worst point on the curve.
- **Flow** — effectively abandoned outside Meta; no ecosystem support.

## Implementation

- All source files are `.ts` / `.tsx`. Do not add `.js` / `.jsx` files; convert any that appear.
- Extend the framework-generated `tsconfig.json` rather than replacing it. Ensure these options on top of the generated baseline:

  ```jsonc
  {
    "compilerOptions": {
      "strict": true,
      "noUncheckedIndexedAccess": true
    }
  }
  ```

- Do not use `any`. When a type is genuinely unknown at a boundary (network response, JSON parse), take it as `unknown` and narrow explicitly.
- Do not use `@ts-ignore`. In the rare case an error must be suppressed, use `@ts-expect-error` with a trailing reason on the same line, so it self-expires when the underlying error goes away.
- Do not weaken compiler options to make an error disappear. Fix the code, or narrow with a type guard.
- Version pin: `typescript` 5 (minors and patches float). Newer majors exist — 7 is the native-port compiler line — but the pin moves only through a menu change with a Migrations entry, once the framework scaffold and typescript-eslint assume the new line.

## Verification

- `pnpm typecheck` exits 0 (script provided by `fe-lint`).
- `node -e "process.exit(require('./node_modules/typescript/package.json').version.startsWith('5.')?0:1)"` exits 0 (pinned major).
- `rg -n "@ts-ignore" --glob '*.ts' --glob '*.tsx'` returns nothing.
- `rg -n ": any\b|<any>|as any" --glob '*.ts' --glob '*.tsx'` returns nothing, or each hit has a written justification in review.

## Sunset

- A successor with native type checking in runtimes reaches production maturity and ecosystem adoption comparable to TypeScript today.
- TypeScript's release cadence or governance stalls in a way that blocks framework upgrades.
