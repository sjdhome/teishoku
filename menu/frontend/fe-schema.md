---
id: fe-schema
status: active
decided: 2026-08-24
requires: [fe-language]
forbids: []
---

## Decision

Use Zod for runtime schema validation at every data boundary, and derive static types from the schemas.

## Scope

Applies wherever untyped reality enters the typed core: network responses, user input, Server Action and route-handler inputs, environment variables, URL and search params, anything read from storage. Does not apply inside the typed core — between functions that already exchange typed values, TypeScript alone is sufficient and re-validating is noise.

## Rationale

- TypeScript types vanish at runtime; every boundary is a place where the compiler's guarantees end. A schema that both validates at runtime and produces the static type (`z.infer`) makes one artifact the single source of truth — no drift between what the code assumes and what it checks.
- Agents are prone to trusting an API's documented shape. A mandatory parse at the boundary converts a silently wrong assumption into a structured, immediate error at the exact edge where it happened.
- Zod is the ecosystem default: form resolvers, framework integrations, and agent training data all assume it, so generated code composes instead of fighting.

## Rejected

- **TypeScript types alone** — compile-time only; a lying API burns you at runtime with no error at the boundary.
- **Hand-rolled type guards** — drift from the types they claim to guard, are rarely tested, and multiply per boundary.
- **Yup** — predates the inference-first design; weaker type derivation.
- **io-ts** — sound but imposes an FP dialect the rest of the stack doesn't speak.
- **Valibot / ArkType** — genuinely interesting (smaller bundles, faster checks), but ecosystem integration and agent familiarity still trail Zod. Revisit per Sunset.

## Implementation

- Define schemas next to the boundary they guard (the API module, the action, the form), or in `lib/schemas/` when shared. Compose existing schemas (`.extend`, `.pick`, `.omit`) instead of redefining shapes.
- Derive types exclusively with `z.infer<typeof schema>`; never hand-write an interface that duplicates a schema.
- Parse at the edge, then pass typed data inward. Use `.parse` where a failure is a bug (own API, env), `.safeParse` where failure is an expected case to handle (user input, third-party APIs).
- Validate environment variables once, in a dedicated module imported at startup; the rest of the app imports the parsed result, never `process.env` directly.
- Never bridge a boundary with `as` casts; a cast where a parse belongs is a review-blocking defect.
- Version pin: `zod` 4 (minors and patches float; the next major enters only through a menu change with a Migrations entry).

## Verification

- `pnpm typecheck` exits 0.
- `node -e "process.exit(require('./node_modules/zod/package.json').version.startsWith('4.')?0:1)"` exits 0 (pinned major).
- `rg -n "process\.env" --glob '*.ts' --glob '*.tsx'` — hits only in the env schema module (and framework config files).
- `rg -n "as unknown as|as any"` returns nothing in boundary modules.

## Sunset

- The Standard Schema effort (or a successor) makes schema libraries interchangeable and a lighter library reaches Zod's integration breadth — re-evaluate for bundle size.
- TypeScript or the platform gains native runtime validation good enough to retire a userland library.
