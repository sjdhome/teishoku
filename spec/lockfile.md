## teishoku.lock

`teishoku.lock` lives at the root of a user project and is the authoritative record of which menu version and which decisions the project is built on. Agents treat it as read-only outside the flows defined here.

### Format

JSON, one object:

```json
{
  "spec": 1,
  "repo": "https://github.com/OWNER/teishoku",
  "track": null,
  "resolved": "<full 40-character commit hash>",
  "applied": ["fe-language", "fe-framework"]
}
```

| Field | Rule |
| --- | --- |
| `spec` | Lockfile format version. Currently `1`. |
| `repo` | Menu repository location: a git URL, or a local path before the repository is published. |
| `track` | `null` for the default bare-hash pin. Set to an LTS branch name (e.g. `lts/2026.08`) only as part of a paid support arrangement; the agent then follows that branch and updates `resolved` from it. |
| `resolved` | The pinned menu version. Always a full commit hash. All menu content is read at this commit. |
| `applied` | Decision IDs this project has actually adopted. Advisories and pitfalls are filtered against this list. |

### Rules

- Created when a project first adopts Teishoku: `resolved` is set to the then-current tip of `main`, `applied` starts empty and grows as decisions are implemented.
- `resolved` changes only through the explicit upgrade flow (see `spec/versioning.md`) or LTS tracking. Never as a side effect.
- A project whose real state contradicts the lockfile (mixed versions, forced upgrades, hand-edits) is in an **unsupported state**; see `spec/versioning.md`.
