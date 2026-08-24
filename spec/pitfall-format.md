## Pitfall format

A pitfall records a verified answer to a problem hit while executing a menu decision. The decision itself is not wrong (that would be an advisory); the road has a trap, and the answer is known.

Pitfalls are read from the tip of `main` so that projects pinned to older menu versions still receive answers discovered later. Files live under `pitfalls/` and are never deleted.

### Frontmatter

| Field | Required | Rule |
| --- | --- | --- |
| `id` | yes | `pf-` followed by a short kebab-case slug, e.g. `pf-vite-proxy-websocket` |
| `affected` | yes | Non-empty list of decision IDs |
| `resolved-in` | yes | Commit hash if some menu version avoids this trap entirely (projects containing it skip the entry), else `null` |

### Body sections

Required `##` headings:

| Section | Content |
| --- | --- |
| `Symptom` | What the agent or user observes |
| `Cause` | The actual underlying cause |
| `Resolution` | The verified fix, with code or commands where useful |

### Curation

Pitfall entries follow the same discipline as the menu: only answers the author has verified are merged. Reports arrive as issues; unverified workarounds do not enter the directory.
