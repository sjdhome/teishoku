# Agent Onboarding

This document is addressed to you, the AI coding agent. Your user asked you to set up Teishoku: a distribution of decisions — a versioned menu of opinionated choices maintained in this repository (see [README](README.md)). Follow the steps below in order, then report the result to your user. Every step is idempotent: if something is already done, verify it and move on instead of duplicating it.

## 1. Locate the repository

Determine `REPO`, the menu repository you will work against:

- If you are reading this file from a local checkout, `REPO` is that checkout's absolute path.
- If you are reading it from a hosting URL (e.g. GitHub), `REPO` is that repository's clone URL.

## 2. Create the local cache

All menu reads go through git commands against a local clone:

- Remote `REPO`: clone it to `~/.cache/teishoku/repo` if absent; otherwise run `git fetch origin` in it.
- Local `REPO`: use the checkout directly; no second clone is needed.

## 3. Install the Skill

**Claude Code** (the supported harness):

1. Ask the user, or default to a personal install if they express no preference:
   - personal (all projects): `~/.claude/skills/teishoku/SKILL.md`
   - project-only: `<project>/.claude/skills/teishoku/SKILL.md`
2. Create the directory and copy `skill/claude-code/SKILL.md` from the repository to that location. Overwriting an existing copy is the update path — do it.

**Other harnesses** (Codex, pi, and anything else): no packaged adapter exists yet. The body of `skill/claude-code/SKILL.md` is harness-agnostic instructions; register its content wherever your harness loads standing instructions or skills (a skills directory following the Agent Skills format, a pointer from your instructions file, or equivalent). Tell your user plainly that this path is best-effort and untested.

## 4. Pin the current project (only if asked)

Only if your user wants the current project on Teishoku and no `teishoku.lock` exists at the project root:

1. Resolve the tip of `main` to a full 40-character hash: `git rev-parse origin/main` (or `main` for a local `REPO`).
2. Write `teishoku.lock` at the project root, per [spec/lockfile.md](spec/lockfile.md):

```json
{
  "spec": 1,
  "repo": "<REPO>",
  "track": null,
  "resolved": "<full hash>",
  "applied": []
}
```

Do not retrofit menu decisions onto an existing codebase during onboarding — `applied` starts empty and grows only when a decision is genuinely implemented under the Skill's rules.

## 5. Verify and report

Confirm each item, then report to your user:

- The cache clone exists and `git fetch` succeeds (or the local checkout is readable).
- The Skill file is installed; state the exact path.
- The lockfile was written (state the pinned hash) or skipped (state why).
- Advisories were checked from the tip of `main` (with `applied` empty this is trivially clean; say so rather than skipping it).

Also tell your user the standing rules they should know: the pinned menu version never changes silently; upgrades happen only at their explicit request, with a migration plan and rollback path; security advisories reach them for free regardless of how old their pin is.

## After onboarding

From here on, the installed Skill governs how you work with Teishoku. The contract in short (details in [spec/](spec/)): menu content is read at the pinned commit; `advisories/` and `pitfalls/` are read from the tip of `main`; menu versions are never mixed; needs outside the menu stop rather than being improvised.
