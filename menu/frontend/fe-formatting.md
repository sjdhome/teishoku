---
id: fe-formatting
status: active
decided: 2026-08-24
requires: [fe-build]
forbids: []
---

## Decision

Use Prettier with its default configuration as the only code formatter, enforced in CI.

## Scope

Every file type Prettier supports in the repository: TypeScript, CSS, JSON, Markdown, YAML. This decision covers formatting only; linting and type checking belong to `fe-lint`, testing to `fe-testing`.

## Rationale

- Formatting is the canonical decision-that-should-not-be-a-decision: any consistent answer beats every debate about the answer. Prettier's defaults are the most widely shared answer in the ecosystem.
- With agents writing most code, an enforced formatter is what keeps diffs reviewable: it eliminates style drift between sessions and between agents, so every diff line is semantic.
- Defaults are kept deliberately: each config deviation is one more thing to defend, document, and re-apply on every new machine and project. The value of Prettier is the absence of choices.

## Rejected

- **Biome (formatter)** — impressively fast and converging on parity, but Tailwind class sorting and long-tail language support still trail the Prettier plugin ecosystem. Revisit per Sunset.
- **ESLint stylistic rules** — linters make poor formatters; partial coverage, endless rule tuning, deprecated upstream.
- **dprint** — fast, but a niche default with no ecosystem gravity.
- **No formatter** — with multiple agents and sessions writing code, style entropy is guaranteed and permanent diff noise follows.

## Implementation

- Add Prettier as a dev dependency. Create `.prettierrc` containing only what is strictly non-default:

  ```json
  {
    "plugins": ["prettier-plugin-tailwindcss"]
  }
  ```

  The plugin line applies only when `fe-styling` is adopted; otherwise the file is `{}`, serving purely as the project-root marker.

- Add a `.prettierignore` for generated output (`.next/`, build artifacts, lockfiles if noisy).
- Version pin: `prettier` 3 (minors and patches float; the next major enters only through a menu change with a Migrations entry). `prettier-plugin-tailwindcss` is pre-1.0 and floats on its 0.x line until it reaches 1.0.
- Wire the `format` and `format:check` scripts required by `fe-build` to `prettier --write .` and `prettier --check .`.
- CI runs `pnpm format:check`; a formatting diff fails the build.
- Do not add per-file or inline `prettier-ignore` except around content whose layout is data (e.g. aligned tables in fixtures), with a reason nearby.

## Verification

- `pnpm format:check` exits 0.
- `node -e "process.exit(require('./node_modules/prettier/package.json').version.startsWith('3.')?0:1)"` exits 0 (pinned major).
- `.prettierrc` contains no options that merely restate or tweak defaults.
- CI configuration contains a step that fails on unformatted files.

## Sunset

- Biome (or a successor) reaches Prettier parity on Tailwind class sorting and supported file types while remaining the ecosystem's momentum choice — then re-evaluate for the speed win.
- Prettier becomes unmaintained or its defaults fork the ecosystem.
