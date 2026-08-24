---
id: fe-build
status: active
decided: 2026-08-24
requires: []
forbids: []
---

## Decision

Use pnpm as the package manager, with the toolchain pinned by major version at this menu version: Node.js 24 and pnpm 11. Every project defines a standard package-scripts contract: `dev`, `build`, `lint`, `format`, `format:check`. The build tool itself is whatever the framework decision (`fe-framework`) ships; it is not chosen separately.

## Scope

All frontend projects. Multi-package repositories use pnpm workspaces rather than a separate monorepo tool. This decision fixes the task entry points, not their implementations — what `lint` runs is decided by `fe-lint`, what `format` runs by `fe-formatting`, what `build` runs by `fe-framework`. It also fixes the toolchain's major versions (Node.js, pnpm); minors and patches float within the pinned major. The framework's own major is pinned in `fe-framework`.

## Rationale

- pnpm's strict, symlinked `node_modules` refuses phantom dependencies: importing a package that isn't declared fails immediately. Agents introduce exactly this class of bug — an import that happens to resolve through hoisting — and pnpm turns it into an instant, local error.
- The content-addressed store makes installs fast and disk-cheap across the many small projects and worktrees an agent-driven workflow produces.
- The scripts contract is the stable interface between tools and humans/agents/CI: everything invokes `pnpm build`, `pnpm format:check`, never raw tool commands. Tool churn stays inside `package.json`; verification steps across this menu survive a tool swap unchanged.
- Pinning majors is what makes a menu version reproducible across machines, agents, and time: majors carry behavior changes, while minors and patches keep flowing for fixes. Node.js 24 is the current LTS line; pnpm 11 is the current stable major. New majors enter only as menu changes with Migrations entries.

## Rejected

- **npm** — no strictness against phantom dependencies, slower installs, weakest workspace story. Being the default is its only advantage.
- **Yarn classic (v1)** — frozen upstream; no reason for new projects.
- **Yarn Berry (PnP)** — strictness comparable to pnpm, but PnP still causes long-tail ecosystem friction that costs more than it saves.
- **Bun (as package manager)** — very fast, but its value proposition pulls toward adopting the Bun runtime too; not paying that coupling for install speed alone. Revisit per Sunset.

## Implementation

- Declare the package manager in `package.json` via `devEngines.packageManager`, constrained to the pinned major:

  ```json
  {
    "devEngines": {
      "packageManager": {
        "name": "pnpm",
        "version": ">=11.0.0 <12.0.0",
        "onFail": "download"
      }
    }
  }
  ```

  pnpm resolves the range once, records the exact version in `pnpm-lock.yaml`, and reuses it while it still satisfies the range — reproducible installs without an exact pin in the manifest. `onFail: download` makes pnpm fetch a matching version itself when the local one falls outside the range.
- Do not use the legacy Corepack `packageManager` field: Node.js 25+ no longer distributes Corepack, and pnpm warns about and ignores that field when `devEngines.packageManager` is present. Delete the field where a scaffolder generates it.
- Pin Node.js to major 24: a `.node-version` file containing `24` (read by the version manager decided in `fe-node-manager`, and by CI), plus engine enforcement in `package.json` and `.npmrc`:

  ```json
  {
    "engines": {
      "node": ">=24 <25",
      "pnpm": ">=11 <12"
    }
  }
  ```

  ```ini
  engine-strict=true
  ```

  `engines.pnpm` is deliberately redundant with `devEngines.packageManager`: pnpm 10 and older ignore `devEngines` silently, while `engine-strict` makes them refuse outright. Corepack is not used anywhere in this setup.
- Commit `pnpm-lock.yaml`. Never commit a second lockfile; delete any `package-lock.json` or `yarn.lock` that appears.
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
- `node -e "const pm=require('./package.json').devEngines?.packageManager;if(pm?.name!=='pnpm'||!pm?.version)process.exit(1)"` exits 0.
- `node -e "process.exit('packageManager' in require('./package.json')?1:0)"` exits 0 (no legacy Corepack field).
- `.node-version` contains `24`; `node -e "const e=require('./package.json').engines;if(e?.node!=='>=24 <25'||e?.pnpm!=='>=11 <12')process.exit(1)"` exits 0; `.npmrc` contains `engine-strict=true`.
- `node --version` reports major 24 and `pnpm --version` reports major 11 on the machine running verification.
- `node -e "const s=require('./package.json').scripts;for(const k of ['dev','build','lint','format','format:check'])if(!s?.[k])process.exit(1)"` exits 0.
- `pnpm install --frozen-lockfile` succeeds from a clean checkout.

## Sunset

- npm or Bun reaches pnpm's strictness and workspace quality while holding a decisive speed or simplicity advantage, with ecosystem momentum behind it.
- pnpm becomes unmaintained or breaks compatibility with the Node.js ecosystem's direction.
- A pinned major approaches end of maintenance (Node.js 24 LTS) or stops receiving fixes (pnpm 11) — repin to the then-current major through a menu change with a Migrations entry.

## Migrations

### Toolchain repinning: Corepack `packageManager` field → `devEngines`; Node.js 24 and pnpm 11 pinned

- **Starting menu version:** `94c6763e6de59432f65d37074d472d17302030fc` and earlier (the guidance dates from the initial ruling).
- **What breaks:** `Implementation` previously required the Corepack `packageManager` field (`"packageManager": "pnpm@<version>"`) and did not pin the toolchain. Node.js 25+ no longer distributes Corepack, pnpm documents the field as legacy, and pnpm ignores it (with a warning) when `devEngines.packageManager` is present. This change replaces the field with `devEngines.packageManager` (requires pnpm 11 or later) and adds the Node.js 24 pin (`.node-version`, `engines`, `engine-strict`). Projects upgrading past this change fail the new Verification checks until all of it is in place.
- **Migration steps:**
  1. Confirm the machine runs Node.js 24 and pnpm 11+ (`node --version`, `pnpm --version`); upgrade the toolchain first if not.
  2. In `package.json`, remove the `packageManager` field, add the `devEngines.packageManager` block from `Implementation`, and add the `engines` block.
  3. Create `.node-version` containing `24`; add `engine-strict=true` to `.npmrc` (create it if absent, preserve unrelated settings).
  4. Run `pnpm install` so the resolved pnpm version is recorded in `pnpm-lock.yaml`; commit all changed files together.
- **Verification:** every check in `Verification` exits 0; `pnpm install --frozen-lockfile` succeeds from a clean checkout.
- **Rollback:** restore the previous `package.json`, `pnpm-lock.yaml`, `.npmrc` from git and delete `.node-version`. The old field keeps working on pnpm 10, and on Node.js 24 or earlier with Corepack.
