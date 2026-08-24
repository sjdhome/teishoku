#!/usr/bin/env python3
"""Validate the Teishoku repository.

Checks decision, advisory and pitfall files against the formats in spec/,
verifies cross-references, and checks the append-only ID registry.
Stdlib only. Frontmatter uses the constrained subset defined in
spec/decision-format.md: flat `key: value`, inline lists, null.
"""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ADV_ID = re.compile(r"^adv-[0-9]{4}$")
PF_ID = re.compile(r"^pf-[a-z0-9]+(-[a-z0-9]+)*$")
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
COMMIT = re.compile(r"^[0-9a-f]{7,40}$")

errors = []


def err(path, msg):
    errors.append(f"{path.relative_to(ROOT)}: {msg}")


def md_files(directory):
    d = ROOT / directory
    if not d.is_dir():
        return []
    return [p for p in sorted(d.rglob("*.md")) if p.name != "README.md"]


def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        err(path, "missing frontmatter")
        return None, ""
    fm = {}
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return fm, "\n".join(lines[i + 1 :])
        if not line.strip():
            continue
        if ":" not in line:
            err(path, f"unparseable frontmatter line: {line!r}")
            continue
        key, _, raw = line.partition(":")
        key, raw = key.strip(), raw.strip()
        if raw in ("null", ""):
            fm[key] = None
        elif raw.startswith("[") and raw.endswith("]"):
            inner = raw[1:-1].strip()
            fm[key] = [x.strip() for x in inner.split(",") if x.strip()] if inner else []
        else:
            fm[key] = raw
    err(path, "unterminated frontmatter")
    return None, ""


def headings(body):
    return [m.group(1).strip() for m in re.finditer(r"^## +(.+?) *$", body, re.M)]


def want(path, fm, field, pattern=None, choices=None, allow_null=False):
    val = fm.get(field)
    if val is None:
        if allow_null and field in fm:
            return None
        err(path, f"missing or null field: {field}")
        return None
    if not isinstance(val, str):
        err(path, f"field {field} must be a scalar")
        return None
    if pattern and not pattern.match(val):
        err(path, f"field {field} malformed: {val!r}")
    if choices and val not in choices:
        err(path, f"field {field} must be one of {sorted(choices)}, got {val!r}")
    return val


def want_list(path, fm, field, required=False, nonempty=False):
    val = fm.get(field)
    if val is None:
        if required and field not in fm:
            err(path, f"missing field: {field}")
        return []
    if not isinstance(val, list):
        err(path, f"field {field} must be a list")
        return []
    if nonempty and not val:
        err(path, f"field {field} must be non-empty")
    return val


def require_headings(path, body, names):
    present = headings(body)
    for name in names:
        if name not in present:
            err(path, f"missing section: ## {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="git ref to enforce append-only ID registry against")
    args = ap.parse_args()

    decisions = {}
    refs = []  # (path, decision-id) references to resolve

    for path in md_files("menu"):
        fm, body = parse(path)
        if fm is None:
            continue
        did = want(path, fm, "id", pattern=SLUG)
        status = want(path, fm, "status", choices={"active", "superseded", "retired"})
        want(path, fm, "decided", pattern=DATE)
        for f in ("requires", "forbids"):
            refs += [(path, r) for r in want_list(path, fm, f)]
        sup = fm.get("superseded-by")
        if status == "superseded":
            if not isinstance(sup, str):
                err(path, "status superseded requires superseded-by")
            else:
                refs.append((path, sup))
        elif sup is not None:
            err(path, "superseded-by only allowed with status: superseded")
        require_headings(path, body, ["Decision", "Scope", "Rationale", "Rejected",
                                      "Implementation", "Verification", "Sunset"])
        if did:
            if did in decisions:
                err(path, f"duplicate decision id {did} (also in {decisions[did]})")
            decisions[did] = path.relative_to(ROOT)

    for path in md_files("advisories"):
        fm, _ = parse(path)
        if fm is None:
            continue
        want(path, fm, "id", pattern=ADV_ID)
        want(path, fm, "severity", choices={"critical", "important", "erratum"})
        refs += [(path, r) for r in want_list(path, fm, "affected", required=True, nonempty=True)]
        intro = want(path, fm, "introduced-in")
        if intro and intro != "initial" and not COMMIT.match(intro):
            err(path, f"introduced-in must be a commit hash or 'initial': {intro!r}")
        fixed = want(path, fm, "fixed-in", allow_null=True)
        if fixed and not COMMIT.match(fixed):
            err(path, f"fixed-in must be a commit hash or null: {fixed!r}")
        want(path, fm, "published", pattern=DATE)

    for path in md_files("pitfalls"):
        fm, body = parse(path)
        if fm is None:
            continue
        want(path, fm, "id", pattern=PF_ID)
        refs += [(path, r) for r in want_list(path, fm, "affected", required=True, nonempty=True)]
        resolved = want(path, fm, "resolved-in", allow_null=True)
        if resolved and not COMMIT.match(resolved):
            err(path, f"resolved-in must be a commit hash or null: {resolved!r}")
        require_headings(path, body, ["Symptom", "Cause", "Resolution"])

    for path, ref in refs:
        if ref not in decisions:
            err(path, f"reference to unknown decision id: {ref}")

    reg_path = ROOT / "spec" / "id-registry.txt"
    registry = [l.strip() for l in reg_path.read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.strip().startswith("#")]
    if len(registry) != len(set(registry)):
        err(reg_path, "duplicate entries in registry")
    for did in decisions:
        if did not in registry:
            err(decisions[did], f"decision id {did} not listed in spec/id-registry.txt")
    for rid in registry:
        if rid not in decisions:
            err(reg_path, f"registered id {rid} has no decision file")

    if args.base:
        proc = subprocess.run(
            ["git", "show", f"{args.base}:spec/id-registry.txt"],
            cwd=ROOT, capture_output=True, text=True)
        if proc.returncode == 0:
            old = [l.strip() for l in proc.stdout.splitlines()
                   if l.strip() and not l.strip().startswith("#")]
            for rid in old:
                if rid not in registry:
                    err(reg_path, f"id {rid} removed from registry (append-only, base {args.base})")
        else:
            print(f"note: registry not found at {args.base}, skipping append-only check")

    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)
    print(f"OK: {len(decisions)} decision(s), registry consistent")


if __name__ == "__main__":
    main()
