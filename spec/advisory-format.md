## Advisory format

An advisory declares that something already shipped in the menu is wrong or dangerous: a security problem or a clear erratum. Advisories are the free notification channel promised to every pinned project, and are always read from the tip of `main`.

Files live under `advisories/<year>/` and are never deleted.

### Frontmatter

| Field | Required | Rule |
| --- | --- | --- |
| `id` | yes | `adv-NNNN`, zero-padded, assigned sequentially |
| `severity` | yes | `critical` (act now), `important` (act soon), `erratum` (correction) |
| `affected` | yes | Non-empty list of decision IDs |
| `introduced-in` | yes | Commit hash where the flaw entered the menu, or `initial` |
| `fixed-in` | yes | Commit hash on `main` containing the fix, or `null` if no fix exists yet |
| `published` | yes | `YYYY-MM-DD` |

### Body

Free-form, but must answer: what is wrong, who is affected, what to do now (including mitigations that do not require upgrading).

### Applicability

An advisory applies to a project when all of the following hold:

1. `affected` intersects the lockfile's `applied` list;
2. the pinned commit does **not** contain the fix: `fixed-in` is `null`, or `git merge-base --is-ancestor <fixed-in> <resolved>` fails;
3. the pinned commit contains the flaw: `introduced-in` is `initial`, or `git merge-base --is-ancestor <introduced-in> <resolved>` succeeds.

Ancestry, not dates: LTS branches and `main` do not share a timeline. `fixed-in` refers to `main`; marking of per-branch backports is deferred until the first LTS branch exists and will be added to this spec then.
