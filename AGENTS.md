# Maintainer Conventions

This file is for agents working on this repository itself. If your user asked you to *consume* Teishoku (install the Skill, pin a project), read [ONBOARDING.md](ONBOARDING.md) instead — this file is not for you.

The [README](README.md) and [spec/](spec/) are authoritative for how the distribution works. This file records only the standing conventions that are not written down anywhere else.

## Who decides

- Every ruling in a decision file — the tool choice, the scope, a rejection, a supersession — comes from the author. The agent drafts, restructures, and maintains; it never invents a ruling, changes one, or promotes its own suggestion into the menu without the author's explicit confirmation in that session.
- An agent-proposed detail inside a draft (a config value, a threshold, a policy corner the author did not address) must be flagged to the author for review, not silently embedded.
- Ideas outside the current menu become `planned` rows in the area README or issue candidates — never freshly written decisions.

## Decision granularity

- One decision is the smallest unit someone could adopt independently and an advisory or pitfall could target. When the author rules on part of a planned slot, split the slot into cohesive decisions rather than shipping a half-empty file (precedent: formatting, schema validation and testing were split out of a planned lint/format/typecheck/test slot, which was then renamed `fe-lint`).
- Planned slot names in an area README are free to rename until the ID enters `spec/id-registry.txt`. From that point the ID is immutable (see spec); update all prose references when a planned name changes.

## Authoring loop

For every new or changed decision, in one change: write the file under `menu/<area>/`, append the ID to `spec/id-registry.txt`, activate the row in the area README table (link the file), resolve any "(planned)" prose references that now exist, and run `python3 scripts/validate.py` — it must pass before the work is reported as done.

- `decided` is the date of the author's actual ruling, not the date the file was written.
- Verification sections invoke package scripts (`pnpm <script>`), never raw tool commands (`fe-build` states this for consumers; it applies to menu authoring too).

## Rationale discipline

- Never fabricate the author's production experience. Until the author supplies a real production story for a decision, write the Rationale from the distribution's perspective — agent output reliability, local verifiability, supply-chain restraint — and treat adding real endorsements as open work.
- A rejection that is time-sensitive (a rival tool still maturing) gets its re-evaluation condition in Sunset, so the rejection stays honest as the ecosystem moves.

## Tooling constraints

- `scripts/validate.py` stays dependency-free (Python stdlib only); the constrained frontmatter subset exists so this remains possible. Do not add packages to make validation easier.
- CI checks out with `fetch-depth: 0` because the append-only registry check (`--base`) needs history. Do not "optimize" this away.

## Repository operations

- There is no npm package and none is planned; anything web lives under the author's own domain (`teishoku.sjdhome.com`). Do not register packages or domains.
- When menu content changes, sweep the README's "What is in the menu" and "Status" sections and the area README tables for claims the change made stale (decision counts, "no X yet" statements).
