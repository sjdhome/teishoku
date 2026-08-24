# Teishoku

**A distribution of decisions.**

Teishoku (定食) is a Japanese set meal: a fixed, complete, coordinated combination — no choices to make, reliably good, every day. This repository applies that idea to decision-making: one person's opinionated, versioned menu of decisions — what to choose, how to implement it, and under which conditions it holds — maintained with release-engineering discipline. It is general-purpose: it will grow to cover every kind of decision the author makes and is willing to stand behind. The first productized consumer is coding agents (Claude Code, Codex, pi, ...) executing the web-app menu on behalf of product creators who cannot independently review engineering choices.

## Why

Two problems, one mechanism.

**Decision paralysis.** Every layer of a modern web stack offers a dozen defensible choices, and the energy spent weighing them is energy not spent building. *Rework* — and plenty of books since — made the point long ago: don't burn your best hours agonizing over details; get the thing you actually want to make out the door. The set meal exists so that choosing takes zero time: order it and start building.

**Long-term maintenance.** The real cost of a choice arrives years later — the abandoned library, the breaking major, the security patch nobody applied. A decision on this menu is therefore a maintained artifact, not a recommendation: pinned majors, recorded rationale and rejected alternatives, sunset criteria, migration plans, and advisories that reach even the oldest pin. The deliberation you skip today does not come back as debt tomorrow.

## How it works

- The whole repository is the menu. A **menu version is a git commit hash**.
- Projects record the commit they were built against in a `teishoku.lock` file. Pinning is free, forever, and guarantees reproducibility.
- The agent-facing entry point is a thin [Skill](skill/claude-code/SKILL.md). It reads the lockfile, fetches menu content at the pinned hash, and checks `advisories/` and `pitfalls/` from the tip of `main` — so security errata and known execution traps reach a project even though its content is pinned.
- New menu versions never silently change a project. Upgrades are explicit: migration plan, risk statement, rollback path, user approval.
- **LTS branches** are opened from a commit only when someone commits to paid support for it. LTS patches are as public as everything else; payment buys the maintenance promise (proactive notification, upgrade assistance, SLA), not access to bits. See [spec/versioning.md](spec/versioning.md).

## Setup

Tell your agent:

```text
Read https://github.com/sjdhome/teishoku/blob/master/ONBOARDING.md and set up Teishoku.
```

The agent installs the Skill for its harness and, if you want, pins the current project. See [ONBOARDING.md](ONBOARDING.md).

## What is in the menu

Only decisions the author personally uses and is willing to be accountable for, long term. Requests outside the menu stop — they are recorded as candidates, never improvised.

The menu is organized by area, and areas are added only as real decisions accumulate. The first area is [menu/frontend](menu/frontend/README.md): 16 decisions covering the frontend of standard SaaS / CRUD web apps, from language and framework to testing and error reporting. Backend, infrastructure, tooling and other areas follow the same format when their time comes — content grows out of real use, not the other way around.

## Repository layout

| Path | Purpose |
| --- | --- |
| `ONBOARDING.md` | Agent-facing setup: an agent reads it and configures the Skill itself |
| `menu/` | The decisions themselves (the distribution), organized by area |
| `advisories/` | Security errata and corrections — always read from the tip of `main` |
| `pitfalls/` | Verified answers to traps hit while executing decisions — always read from the tip of `main` |
| `spec/` | Formats and protocols: decision files, `teishoku.lock`, advisories, pitfalls, versioning policy |
| `skill/` | The thin agent Skill (Claude Code first) |
| `scripts/` | CI validation |

## Trust model

You are trusting one chef. The point of this repository is to make that trust inspectable: every decision records its rationale, rejected alternatives, applicable conditions and sunset criteria; the git history records every patch and reversal; advisories record what turned out to be wrong. Technical readers are welcome to audit; the menu's users borrow that public scrutiny.

## License

Dual-licensed by kind. Prose content — everything under `menu/`, `advisories/`, `pitfalls/` and `spec/`, and the documentation pages — is [CC BY 4.0](LICENSE-CC-BY-4.0): reuse it freely, commercially included, with attribution to sjdhome ([sjdhome.com](https://sjdhome.com)). Code — `scripts/`, `.github/`, `skill/`, and the code samples embedded in content files — is [MIT](LICENSE-MIT).

## Status

Pre-1.0. The frontend menu is written (16 decisions) and dogfooded: [teishoku.org](https://teishoku.org) is built from it at a pinned commit, and deploying that site produced the first pitfall entry. There are no advisories yet, and the onboarding flow has not been exercised end-to-end from a cold start. Menu content is not open to contribution (one chef); pitfall reports and out-of-menu candidates are welcome as issues.
