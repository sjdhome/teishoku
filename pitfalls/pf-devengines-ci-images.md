---
id: pf-devengines-ci-images
affected: [fe-build]
resolved-in: null
---

## Symptom

A CI or hosted-build provider fails `pnpm install`, in one of two layers:

1. `ERR_PNPM_UNSUPPORTED_ENGINE` (or a lockfile-version error), with the build log showing a pnpm 10.x — the image's bundled default (Cloudflare Workers Builds / Pages bundles 10.11.1) — even though the project declares pnpm 11 via `devEngines.packageManager`.
2. After overriding the provider's pnpm version: `Invalid package manager specification in package.json (pnpm@>=11.0.0 <12.0.0); expected a semver version`.
3. Any `npx`-based command run inside the project (e.g. a CI deploy command `npx wrangler deploy`) fails with `npm error code EBADDEVENGINES`: npm 11+ enforces `devEngines` and refuses because its own name does not match the declared `pnpm`.

## Cause

Two adoption gaps stack:

1. Provider build images select which pnpm binary to run *before* pnpm ever reads the manifest; images that predate `devEngines` neither parse it nor auto-upgrade. The loud failure is `fe-build`'s `engines.pnpm` + `engine-strict=true` guard working as designed: an old pnpm is refused instead of silently producing a divergent install.
2. Images that provision pnpm through Corepack (Cloudflare does) then hit Corepack's own limitation: when `packageManager` is absent, Corepack reads `devEngines.packageManager` but accepts only an exact semver version, never a range (nodejs/corepack#729, pnpm/pnpm#11388). The legacy `packageManager` field, which would satisfy Corepack, is deliberately absent per `fe-build`.

## Resolution

Configure the provider; do not re-add the Corepack `packageManager` field and do not narrow `devEngines` to an exact version.

- Cloudflare Workers Builds / Pages: add two build environment variables (Workers project → Settings → Build → Build variables and secrets):
  - `PNPM_VERSION` — the pinned major's current version, e.g. `11.23.0` (selects the binary the image provisions);
  - `COREPACK_ENABLE_PROJECT_SPEC=0` — stops the Corepack shim from re-reading the project's spec, so it runs the provisioned version instead of choking on the range. Verified: reproduces and clears the exact error locally with corepack 0.34; `engine-strict` still rejects any wrong version that slips through.
  - The Node.js version needs nothing: the image reads `.node-version`.
- Other providers: apply the same two-layer thinking — a version override matching `engines.pnpm`'s major, plus `COREPACK_ENABLE_PROJECT_SPEC=0` wherever the image routes pnpm through Corepack.
- The `EBADDEVENGINES` variant is not a trap but the guard working: npm correctly refuses to operate in a pnpm project. Replace `npx <tool>` with `pnpm exec <tool>` (project dependency, version from the lockfile) or `pnpm dlx <tool>`, per `fe-build`.

When provider images either honor `devEngines.packageManager` natively or ship a Corepack that accepts ranges, these overrides can be removed.
