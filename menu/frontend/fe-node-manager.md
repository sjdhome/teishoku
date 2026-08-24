---
id: fe-node-manager
status: active
decided: 2026-08-24
requires: [fe-build]
forbids: []
---

## Decision

Use fnm as the Node.js version manager on development machines. It selects the Node version from the `.node-version` file pinned by `fe-build`.

## Scope

Developer machines — human or agent — working on menu projects. Not CI: runners set up Node natively from `.node-version` (e.g. `actions/setup-node` with `node-version-file`). Not production: containers and servers pin Node in the base image. The pin itself (which major) belongs to `fe-build`; this decision only covers how a machine honors it.

## Rationale

- fnm reads the `.node-version` file this menu already commits, so machine-side setup adds zero project-side artifacts: one pin file, every tool reads it.
- A single fast native binary (Rust) with per-shell auto-switching (`--use-on-cd`): entering a project selects its pinned Node with no measurable shell startup cost. nvm's shell-function design costs hundreds of milliseconds per shell — friction multiplied across the many shells an agent-driven workflow spawns.
- Native Windows, macOS, and Linux support from the same tool — no parallel instructions per platform.

## Rejected

- **nvm** — the incumbent, but slow shell initialization, no native Windows support, and no remaining advantage over fnm.
- **mise** — excellent and fast, and the strongest alternative; but it is a polyglot toolchain manager with its own config file and task runner. This menu needs exactly one runtime managed, and the scripts contract (`fe-build`) already owns tasks. Revisit per Sunset.
- **Volta** — pins versions in a `"volta"` field in `package.json`, a second source of truth next to `.node-version`; JavaScript-only scope without fnm's simplicity.
- **asdf** — plugin architecture and shim indirection cost speed and debuggability for no gain at single-runtime scope.
- **n, or system/Homebrew Node** — one global version at a time defeats per-project pinning entirely.
- **pnpm `devEngines.runtime`** — reaches only what runs through pnpm scripts (bare `node` follows the pin only from pnpm 12); usable later as the sole mechanism, not yet. Revisit per Sunset.

## Implementation

- Install once per machine: `brew install fnm` (macOS), `winget install Schniz.fnm` (Windows), or the official install script / cargo elsewhere.
- Add the shell hook with auto-switching to the shell profile: `eval "$(fnm env --use-on-cd --shell zsh)"` (adjust `--shell` for bash/fish; PowerShell per fnm docs).
- In a project, `fnm install` installs the version named by `.node-version`; from then on entering the directory switches automatically. When a menu upgrade changes `.node-version`, run `fnm install` again.
- Do not enable fnm's Corepack integration (`--corepack-enabled`); the menu does not use Corepack (`fe-build`).
- Nothing is committed to the repository for this decision: the only project-side artifact is `.node-version`, owned by `fe-build`.
- CI does not install fnm: use the runner's native mechanism reading `.node-version` (GitHub Actions: `actions/setup-node` with `node-version-file: .node-version`).

## Verification

- `fnm --version` succeeds in a fresh shell.
- After `cd` into a menu project: `fnm current` and `node --version` both report a version matching `.node-version` (major 24 at this menu version).
- `command -v node` resolves inside fnm's multishell path, not to a system-wide Node.

## Sunset

- fnm maintenance stalls against new Node.js release lines.
- mise (or a successor) becomes the ecosystem default so decisively that agent training data and documentation assume it — re-evaluate the single-tool trade-off.
- pnpm's `devEngines.runtime` makes bare `node` follow the manifest pin reliably enough to retire a separate version manager.
