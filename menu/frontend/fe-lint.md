---
id: fe-lint
status: active
decided: 2026-08-24
requires: [fe-build, fe-language, fe-formatting]
forbids: []
---

## Decision

Use ESLint (flat config) with typescript-eslint's type-checked recommended rules plus the framework's config as the linter. Type checking gets its own `typecheck` script wrapping `tsc --noEmit`.

## Scope

Semantic and correctness linting for all TypeScript source. Formatting is explicitly out of scope (`fe-formatting` owns it); stylistic ESLint rules are disabled, not tuned.

## Rationale

- Linting catches the bug class the compiler allows and the formatter ignores — above all `no-floating-promises` and `no-misused-promises` from the type-checked rule set, which flag the single most common agent-written async bug: a dropped promise that swallows its error.
- ESLint remains the only linter with mature type-aware rules and the framework's official plugin (React hooks rules, Next.js-specific checks). Alternatives win on speed but not on what they can see.
- Rule budget is deliberately small: shared recommended presets, no bespoke rule garden. Every custom rule is a config to defend and a source of agent/CI friction; deviations need a stated reason.

## Rejected

- **Biome (linter)** — fast, but no type-aware rules, which is where linting earns its keep here. Revisit per Sunset.
- **oxlint** — same shape: excellent speed, no type-aware analysis yet; usable later as an additive fast pass, not a replacement.
- **Preset stacks like Airbnb** — stylistic-heavy legacy configs that fight the formatter and lag flat-config support.
- **No linter** — `tsc` alone accepts floating promises, unused escape hatches, and hook misuse; those are exactly the agent failure modes worth automating away.

## Implementation

- Dev dependencies: `eslint`, `typescript-eslint`, the framework's ESLint config (`eslint-config-next`), and `eslint-config-prettier`.
- `eslint.config.mjs` at the project root composing, in order: `typescript-eslint` `recommendedTypeChecked` (with `parserOptions.projectService`), `next/core-web-vitals`, and `eslint-config-prettier` last to disable anything stylistic.
- Additional rules are allowed only with a comment stating why; keep the custom set near zero.
- Wire the `fe-build` contract's `lint` script to `eslint .` (do not use the deprecated `next lint` wrapper). Add `"typecheck": "tsc --noEmit"` alongside the contract scripts; CI runs `pnpm lint` and `pnpm typecheck`.
- Suppressions use single-line `eslint-disable-next-line <rule>` with a reason; file-wide or blanket disables are review-blocking.
- Version pins at this menu version (minors and patches float; next majors enter only through a menu change with a Migrations entry): `eslint` 9, `typescript-eslint` 8, `eslint-config-prettier` 10. `eslint-config-next` follows the framework major (`fe-framework`, 16). ESLint 10 exists; the pin stays at 9 — the major the framework config and scaffold are verified against — until repinned.

## Verification

- `pnpm lint` exits 0.
- `pnpm typecheck` exits 0.
- `node -e "const M={eslint:9,'typescript-eslint':8,'eslint-config-prettier':10};for(const [p,m] of Object.entries(M))if(!require('./node_modules/'+p+'/package.json').version.startsWith(m+'.'))process.exit(1)"` exits 0 (pinned majors).
- `rg -n "eslint-disable(?!-next-line)" --pcre2 --glob '*.ts' --glob '*.tsx'` returns nothing.

## Sunset

- oxlint or Biome ships type-aware rules covering the promise-safety set with framework plugin parity — re-evaluate for the speed win, aligned with `fe-formatting`'s Sunset.
- ESLint or typescript-eslint maintenance stalls against new TypeScript releases.
