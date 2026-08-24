## Versioning and support policy

### Version layers

| Layer | Carrier |
| --- | --- |
| Menu version | Git commit hash of this repository |
| Decision | Stable `id` in each decision file (`spec/id-registry.txt` is append-only) |
| Project snapshot | `teishoku.lock` (`resolved` + `applied`) |
| Dependency versions | Out of scope here; decisions may specify them in `Implementation` |

### Channels

- **`main`** is the latest menu. New projects pin its tip at creation time.
- **LTS branches** (`lts/<YYYY.MM>`) are maintenance lines. One is opened from a commit only when someone commits to paid support based on it. Opening a branch is a promise, not a git operation: it is never done speculatively. When multiple customers need support, they are consolidated onto a shared baseline (a free, assisted upgrade to the nearest LTS base) rather than one branch per customer.
- All branches, including LTS, are public. Payment buys the maintenance promise — proactive notification, upgrade assistance, an SLA, a commitment to keep a version working — not access to patches.

### Free / paid boundary

Free for every project, forever: pinning, reproducibility, advisories (including on old versions), upgrade prompts with risk framing, and the public menu itself. Paid: LTS maintenance of a fixed menu version, upgrade assistance, SLA. Detailed LTS terms (window, number of supported lines, pricing) are defined when the first paid commitment exists, not before.

### Upgrades

- A new menu version never changes an existing project. The Skill may surface that upgrades exist, always with risk framing.
- An upgrade happens only at the user's explicit request, and only through: migration plan derived from the target version's `Migrations` sections, risk statement, backup and rollback path, then user approval, then updating `resolved`.

### Supported state

```text
supported   = lockfile consistent with the project,
              pinned to a hash or tracking an LTS branch
unsupported = forced upgrades, mixed menu versions, hand-edited
              divergence from applied decisions
```

Leaving the supported state is the user's right — the project is theirs. It is detected and stated plainly, not punished; advisories still surface, but no promise covers the divergent parts. Assisted return to a supported state is a candidate paid service once real demand appears.
