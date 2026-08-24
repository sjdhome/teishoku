---
id: fe-styling
status: active
decided: 2026-08-24
requires: []
forbids: []
---

## Decision

Use Tailwind CSS (v4 line) as the styling system. Styles live as utility classes in markup, not in separate stylesheets.

## Scope

All component and page styling. A single global stylesheet is allowed only for what utilities cannot express: font-face declarations, design tokens, base resets, and third-party embed overrides. Does not prescribe a component library (that is `fe-components`, planned).

## Rationale

- Colocation removes the two chronic costs of stylesheet-based CSS: inventing names for things that don't need names, and hopping between files to understand one element. A component's markup is its complete visual truth.
- Dead styles cannot accumulate — deleting markup deletes its styling. On long-lived projects this matters more than any authoring-time argument.
- Tailwind is the dominant styling idiom in current agent training data. Agents produce correct, idiomatic utility classes far more reliably than correct BEM or CSS-in-JS, and a class string is verifiable locally without tracing a cascade.
- v4's CSS-first configuration (`@theme`) keeps design tokens in one CSS file with no JavaScript config to drift.

## Rejected

- **CSS Modules** — better than global CSS, but reintroduces naming and file-hopping, and offers no shared design-token vocabulary.
- **styled-components / Emotion** — runtime CSS-in-JS conflicts with Server Components and adds bundle and render cost for no expressive gain.
- **Plain global CSS / BEM** — discipline-dependent; decays under multiple authors, and agents are unreliable at maintaining the naming convention.
- **Inline `style` attributes** — no pseudo-classes, no media queries, no token system.

## Implementation

- Install per current Tailwind v4 docs for Next.js. Configuration is CSS-first: the global stylesheet starts with `@import "tailwindcss";` and design tokens are declared in an `@theme` block. Do not create `tailwind.config.js` unless a plugin strictly requires it.
- Express all design constants (colors, spacing beyond the default scale, fonts, radii) as `@theme` tokens; do not scatter arbitrary values like `p-[13px]` — an arbitrary value appearing twice becomes a token.
- Do not use `@apply` except for genuinely global primitives that cannot live in a component; a handful per project, not a pattern.
- Conditional classes use the `cn` helper from `fe-components` (plain `clsx` in projects without it); never build class strings by ad-hoc concatenation.
- Class order is enforced mechanically by `prettier-plugin-tailwindcss` (see `fe-formatting`); never hand-sort.
- Version pin: `tailwindcss` 4 — the v4 line named in Decision (minors and patches float). The next major enters only through a menu change with a Migrations entry.

## Verification

- Build succeeds and utilities take effect (a `bg-red-500` smoke test renders red).
- `node -e "process.exit(require('./node_modules/tailwindcss/package.json').version.startsWith('4.')?0:1)"` exits 0 (pinned major).
- `rg -n "@apply"` — hits are few and each is a deliberate global primitive.
- `rg -n "styled-components|@emotion" package.json` returns nothing.
- `rg -no "\-\[[^]]+\]" --glob '*.tsx' | sort | uniq -c | sort -rn | head` — no arbitrary value repeats across the codebase.

## Sunset

- Native CSS (scoping, functions, mixins) plus editor tooling erases the utility-class advantage for new code.
- A Tailwind major release abandons the utility-in-markup model or the upgrade cost exceeds a rewrite of the styling layer.
