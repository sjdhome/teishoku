## Decision file format

One decision per Markdown file under `menu/`. A decision is the unit that projects adopt, advisories flag, and pitfalls reference.

### Frontmatter

Frontmatter is a constrained YAML subset so that agents and CI can parse it without dependencies: flat `key: value` lines only; values are a bare string, `null`, or an inline list `[a, b]`. No nesting, no quoting.

| Field | Required | Rule |
| --- | --- | --- |
| `id` | yes | Short kebab-case slug, e.g. `fe-framework`. **Immutable forever.** Files may move or be renamed; the ID may not. Listed in `spec/id-registry.txt` (append-only). |
| `status` | yes | `active`, `superseded`, or `retired` |
| `decided` | yes | `YYYY-MM-DD` of the original ruling |
| `requires` | no | List of decision IDs this decision depends on |
| `forbids` | no | List of decision IDs or named combinations this decision must not be mixed with |
| `superseded-by` | when `status: superseded` | ID of the replacing decision |

### Body sections

Required `##` headings, in this order:

| Section | Content |
| --- | --- |
| `Decision` | The ruling in one or two sentences: use X |
| `Scope` | When this decision applies, and when it does not |
| `Rationale` | Why, backed by the author's own production use |
| `Rejected` | Alternatives considered, and why each was rejected |
| `Implementation` | Executable spec for agents: directories, configuration, code patterns, anti-patterns |
| `Verification` | How an agent self-checks: commands and expected outcomes |
| `Sunset` | Signals that would trigger re-evaluation of this decision |

Optional heading:

| Section | Content |
| --- | --- |
| `Migrations` | Appended when a breaking change lands: one entry per change, stating the starting menu version (commit), what breaks, migration steps, verification, rollback. Entries are never removed. Upgrade flows read the **target** version's `Migrations` sections. |

### Lifecycle rules

- Decision files are **never deleted**. A reversed decision becomes `status: superseded` with `superseded-by`; a decision dropped without replacement becomes `retired`. History stays in place.
- A breaking change to an `active` decision must land in the same commit as its `Migrations` entry.
- Prose diffs are not migration plans; the `Migrations` section is the contract.

### Example

```markdown
---
id: fe-framework
status: active
decided: 2026-08-24
requires: [fe-language]
forbids: []
---

## Decision

...

## Scope

...
```
