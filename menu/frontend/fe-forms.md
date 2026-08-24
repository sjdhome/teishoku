---
id: fe-forms
status: active
decided: 2026-08-24
requires: [fe-framework, fe-schema]
forbids: []
---

## Decision

Use React Hook Form for form state and client-side validation, with validation rules coming from the form's Zod schema via the resolver.

## Scope

All interactive forms: registration, settings, multi-field data entry. A single search box or one-off button does not need a form library. Form UI primitives come from `fe-components` (its Form components are built around React Hook Form); this decision covers the state and validation layer.

## Rationale

- Uncontrolled inputs by default: fields register with refs, so typing does not re-render the form tree. Controlled `useState` forms — the pattern agents produce unprompted — re-render everything on every keystroke and require hand-rolled validation state.
- The Zod resolver makes `fe-schema` the single source of validation truth: the same schema drives client-side field errors, the server-side re-parse, and the inferred TypeScript types of the form values. No duplicated rules to drift.
- React Hook Form is the ecosystem default with the deepest integration surface (shadcn/ui's form primitives are literally built on it), which keeps agent-generated form code idiomatic instead of bespoke.

## Rejected

- **Controlled `useState` per field** — re-render storm, hand-rolled validation, no field-error infrastructure; fine for one input, collapses at three.
- **Formik** — the previous default; maintenance has stalled and its controlled architecture re-renders heavily.
- **TanStack Form** — promising design, but younger, with a smaller integration ecosystem and less agent training data.
- **Plain `<form>` + FormData into a Server Action** — right for trivial forms and kept as the floor for progressive enhancement, but no client-side field errors or dirty-state UX once forms grow.

## Implementation

- `pnpm add react-hook-form @hookform/resolvers`. Create forms with `useForm({ resolver: zodResolver(schema) })`; the schema lives where `fe-schema` puts boundary schemas and types come from `z.infer`.
- Build form markup from the `fe-components` form primitives (`Form`, `FormField`, `FormMessage`), which wire field state, labels, and error display to React Hook Form.
- Submit handlers call the Server Action; the action re-parses its input with the same schema (`fe-schema` — never trust the client copy of validation).
- Use `register` for native inputs; reach for `Controller` only when wrapping a controlled component that cannot expose a ref.
- Do not mirror form values into React state; read them via `watch`/`getValues` where needed.
- Version pins at this menu version (minors and patches float; next majors enter only through a menu change with a Migrations entry): `react-hook-form` 7, `@hookform/resolvers` 5.

## Verification

- `pnpm typecheck` exits 0 — form value types come from schemas, not hand-written interfaces.
- `rg -n "formik" package.json` returns nothing.
- `node -e "const M={'react-hook-form':7,'@hookform/resolvers':5};for(const [p,m] of Object.entries(M))if(!require('./node_modules/'+p+'/package.json').version.startsWith(m+'.'))process.exit(1)"` exits 0 (pinned majors).
- Invalid input shows field-level errors without a server round-trip; the Server Action independently rejects the same invalid payload.

## Sunset

- Server Actions plus platform form primitives evolve to cover field-level validation UX natively, shrinking the library's job.
- React Hook Form's maintenance stalls or a successor (e.g. TanStack Form) becomes the ecosystem default with equal integration depth.
