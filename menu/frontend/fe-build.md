---
id: fe-build
status: active
decided: 2026-08-24
requires: []
forbids: []
---

## Decision

Use pnpm as the package manager. Every project defines a standard package-scripts contract: `dev`, `build`, `lint`, `format`, `format:check`. The build tool itself is whatever the framework decision (`fe-framework`) ships; it is not chosen separately.

## Scope

All frontend projects. Multi-package repositories use pnpm workspaces rather than a separate monorepo tool. This decision fixes the task entry points, not their implementations — what `lint` runs is decided by `fe-lint`, what `format` runs by `fe-formatting`, what `build` runs by `fe-framework`.

## Rationale

- pnpm's strict, symlinked `node_modules` refuses phantom dependencies: importing a package that isn't declared fails immediately. Agents introduce exactly this class of bug — an import that happens to resolve through hoisting — and pnpm turns it into an instant, local error.
- The content-addressed store makes installs fast and disk-cheap across the many small projects and worktrees an agent-driven workflow produces.
- The scripts contract is the stable interface between tools and humans/agents/CI: everything invokes `pnpm build`, `pnpm format:check`, never raw tool commands. Tool churn stays inside `package.json`; verification steps across this menu survive a tool swap unchanged.

## Rejected

- **npm** — no strictness against phantom dependencies, slower installs, weakest workspace story. Being the default is its only advantage.
- **Yarn classic (v1)** — frozen upstream; no reason for new projects.
- **Yarn Berry (PnP)** — strictness comparable to pnpm, but PnP still causes long-tail ecosystem friction that costs more than it saves.
- **Bun (as package manager)** — very fast, but its value proposition pulls toward adopting the Bun runtime too; not paying that coupling for install speed alone. Revisit per Sunset.

## Implementation

- Declare the package manager in `package.json` (`"packageManager": "pnpm@<version>"`) and commit `pnpm-lock.yaml`. Never commit a second lockfile; delete any `package-lock.json` or `yarn.lock` that appears.
- Add dependencies with `pnpm add` / `pnpm add -D`; never edit dependency versions in `package.json` by hand. Use `pnpm dlx` where `npx` would be used.
- Define the five required scripts; a project may add more, but these names are the contract:

  | Script | Runs |
  | --- | --- |
  | `dev` | The framework dev server |
  | `build` | The framework production build |
  | `lint` | The linter over the whole project |
  | `format` | The formatter, writing changes |
  | `format:check` | The formatter, check only |

- Other menu decisions and CI reference tasks by script name (`pnpm build`), never by underlying tool command. One-off tools without a script go through `pnpm exec`.
- CI installs with `pnpm install --frozen-lockfile`.

## Verification

- `pnpm-lock.yaml` exists; `package-lock.json` and `yarn.lock` do not.
- `node -e "const s=require('./package.json').scripts;for(const k of ['dev','build','lint','format','format:check'])if(!s?.[k])process.exit(1)"` exits 0.
- `pnpm install --frozen-lockfile` succeeds from a clean checkout.

## Sunset

- npm or Bun reaches pnpm's strictness and workspace quality while holding a decisive speed or simplicity advantage, with ecosystem momentum behind it.
- pnpm becomes unmaintained or breaks compatibility with the Node.js ecosystem's direction.
