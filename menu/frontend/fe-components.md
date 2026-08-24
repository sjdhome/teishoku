---
id: fe-components
status: active
decided: 2026-08-24
requires: [fe-framework, fe-styling]
forbids: []
---

## Decision

Use shadcn/ui as the component library: components are generated into the repository and owned by the project, not installed as a dependency.

## Scope

UI primitives and common composites (buttons, dialogs, forms UI, tables, dropdowns). Application-specific components are built on top of these, outside the generated directory. Does not cover charts or rich text editors — those are picked per project until a decision exists.

## Rationale

- shadcn/ui's model — copy the component source into your repo — removes the two chronic costs of packaged component libraries: the version treadmill (upstream breaking changes in exchange for fixes you may not need) and theme-fighting (styling against a black box with override APIs). A vendored component cannot break from the outside; it is code you own and edit directly.
- That model is ideal for agent-driven work: the agent reads and modifies the actual component source in-repo instead of reverse-engineering a package's customization API. shadcn/ui is also the dominant component idiom in current agent training data.
- Behavior and accessibility (focus management, ARIA, keyboard interaction) come from the underlying headless primitives (Radix), which are the hard parts not worth hand-rolling; the visual layer is plain Tailwind, composing directly with `fe-styling`.

## Rejected

- **MUI (Material UI)** — Emotion runtime conflicts with Server Components and `fe-styling`; Material design language must be fought to build a distinct product.
- **Ant Design** — heavy, opinionated design language, CSS-in-JS runtime; same shape of problem as MUI.
- **Chakra UI / Mantine** — bring their own styling systems, which would run parallel to Tailwind rather than on top of it.
- **Raw Radix / Headless UI** — what shadcn/ui wraps; choosing them raw means rebuilding shadcn's visual layer by hand for no gain.
- **daisyUI** — Tailwind-native but CSS-only: no behavior or accessibility layer, which is the part worth adopting a library for.

## Implementation

- Initialize with `pnpm dlx shadcn@4 init`; commit `components.json`. Add components one at a time with `pnpm dlx shadcn@4 add <component>` — only the ones actually used, not a bulk import.
- Version pin: the `shadcn` CLI is invoked at major 4 (never `@latest`; the next major enters only through a menu change with a Migrations entry). Generated components are vendored, so their dependencies (Radix, `clsx`, `tailwind-merge`) land at whatever the pinned CLI emits and are project-owned from then on; they are not pinned separately.
- Generated components live in `components/ui/` and are project-owned: editing them is normal and expected. Application composites live in `components/` (or per `fe-project-layout` once it lands) and compose the primitives; do not put app logic inside `components/ui/`.
- Re-running `add` for a component that already exists overwrites local edits — review the diff before accepting, never regenerate blindly.
- Class merging uses the generated `cn` helper (`clsx` + `tailwind-merge`) from `lib/utils`; it supersedes bare `clsx` wherever components accept a `className` prop.
- Theme via the CSS variables shadcn/ui generates in the global stylesheet, kept alongside the `@theme` tokens from `fe-styling`; do not introduce a second theming mechanism.

## Verification

- `components.json` exists and `components/ui/` contains only shadcn-generated (possibly locally edited) components.
- `rg -n "@mui/|antd|@chakra-ui|@mantine" package.json` returns nothing.
- `pnpm build` completes; interactive primitives (dialog, dropdown) pass keyboard-only smoke testing.

## Sunset

- shadcn/ui stops tracking React or Tailwind majors. Because components are vendored, existing projects keep working — the trigger is only for adopting new components.
- The underlying primitive layer (Radix) stalls while the platform or a successor covers accessibility natively — re-evaluate the generation source.
