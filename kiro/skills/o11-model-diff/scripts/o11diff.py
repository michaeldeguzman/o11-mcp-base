#!/usr/bin/env python3
"""Compare two o11snap.py snapshots and report what changed, by element.

Usage:
  o11diff.py BEFORE AFTER --report Reports/modeldiff/task1-diff.md \
      [--scope Reports/modeldiff/scope-task1.txt] [--patch Reports/modeldiff/task1.patch]

The scope file lists the elements the task may change, one per line, as paths
relative to the snapshot without ".cs" (for example "actions/server/CreateOrder"
or "data/DataModel"). Lines starting with # are comments. A trailing * matches a
prefix ("ui/screens/Order*"). Changes not matched are reported as out of scope.

Writes the report (names and line counts only) and, if asked, a unified patch.
Prints a short summary. Never prints model content. Python 3.8+, stdlib only.
"""
import argparse
import difflib
import fnmatch
import json
import os
import sys


def files(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if rel == "manifest.json" or rel.startswith("validation/"):
                continue
            with open(p, encoding="utf-8") as fh:
                out[rel[:-3] if rel.endswith(".cs") else rel] = fh.read().splitlines()
    return out


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--report", required=True)
    ap.add_argument("--scope")
    ap.add_argument("--patch")
    a = ap.parse_args()

    mb, ma = load(os.path.join(a.before, "manifest.json"), {}), load(os.path.join(a.after, "manifest.json"), {})
    if mb.get("module") != ma.get("module"):
        sys.exit("Snapshots are of different modules: %s, %s" % (mb.get("module"), ma.get("module")))
    fb, fa = files(a.before), files(a.after)

    scope = []
    if a.scope:
        with open(a.scope, encoding="utf-8") as f:
            scope = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]

    def in_scope(name):
        return not a.scope or any(fnmatch.fnmatchcase(name, s) for s in scope)

    rows, patch = [], []
    for name in sorted(set(fb) | set(fa)):
        old, new = fb.get(name), fa.get(name)
        if old == new:
            continue
        status = "added" if old is None else "removed" if new is None else "changed"
        d = list(difflib.unified_diff(old or [], new or [], "before/" + name, "after/" + name, lineterm="", n=3))
        plus = sum(1 for l in d if l.startswith("+") and not l.startswith("+++"))
        minus = sum(1 for l in d if l.startswith("-") and not l.startswith("---"))
        rows.append((name, status, plus, minus, in_scope(name)))
        patch.extend(d)

    def vkey(m):
        return (m.get("type"), m.get("ownerPath"), m.get("message"))
    vb = {vkey(m) for m in load(os.path.join(a.before, "validation", "messages.json"), [])}
    va_list = load(os.path.join(a.after, "validation", "messages.json"), [])
    va = {vkey(m) for m in va_list}
    new_v = sorted((k for k in va - vb), key=lambda k: tuple(str(x) for x in k))
    gone_v = sorted((k for k in vb - va), key=lambda k: tuple(str(x) for x in k))

    out_of_scope = [r for r in rows if not r[4]]
    L = []
    L.append("# Model diff: %s" % ma.get("module"))
    L.append("")
    L.append("- Before: `%s`, taken %s, version %s" % (os.path.basename(os.path.normpath(a.before)), mb.get("takenAtUtc"), mb.get("moduleVersion")))
    L.append("- After: `%s`, taken %s, version %s" % (os.path.basename(os.path.normpath(a.after)), ma.get("takenAtUtc"), ma.get("moduleVersion")))
    L.append("- Elements changed: %d (added %d, removed %d, changed %d)" % (
        len(rows), sum(r[1] == "added" for r in rows), sum(r[1] == "removed" for r in rows), sum(r[1] == "changed" for r in rows)))
    L.append("- Scope file: %s" % (("`%s`, %d entries" % (a.scope, len(scope))) if a.scope else "none, so every change is listed without a scope verdict"))
    if a.scope:
        L.append("- Out of scope: %d" % len(out_of_scope))
    L.append("- Validation: %d new, %d resolved (errors after: %d)" % (
        len(new_v), len(gone_v), sum(1 for m in va_list if str(m.get("type", "")).lower() == "error")))
    errs = mb.get("errors", []) + ma.get("errors", [])
    if errs:
        L.append("- Read errors in the snapshots: %d. Elements that failed to read can't be compared; see the manifests." % len(errs))
    sb, sa = mb.get("skippedReferenced"), ma.get("skippedReferenced")
    if sa is not None:
        L.append("- Referenced elements skipped (other modules' elements, per list): before %s, after %s" % (
            sum((sb or {}).values()), sum(sa.values())))
    if mb.get("script") != ma.get("script"):
        L.append("- **Snapshots were taken by different script versions** (%s, %s). Format changes between versions show up as changes; compare only same-version snapshots." % (mb.get("script"), ma.get("script")))
    if mb.get("references") != ma.get("references"):
        L.append("- References changed: before %s, after %s" % (mb.get("references"), ma.get("references")))
    L.append("")
    L.append("## Changes")
    L.append("")
    if rows:
        L.append("| Element | Change | Lines + | Lines - | In scope |")
        L.append("|---|---|---|---|---|")
        for name, status, plus, minus, ok in rows:
            L.append("| `%s` | %s | %d | %d | %s |" % (name, status, plus, minus, ("yes" if ok else "**no**") if a.scope else "n/a"))
    else:
        L.append("No element changed. If a merge was expected, check that it was accepted in Compare and Merge and that the after snapshot was taken after it.")
    if new_v or gone_v:
        L.append("")
        L.append("## Validation messages")
        L.append("")
        for t, p, m in new_v:
            L.append("- New %s: %s (%s)" % (t, m, p))
        for t, p, m in gone_v:
            L.append("- Resolved %s: %s (%s)" % (t, m, p))
    L.append("")
    L.append("Generated by o11diff.py. States only what the snapshots show.")

    os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
    with open(a.report, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    if a.patch:
        with open(a.patch, "w", encoding="utf-8") as f:
            f.write("\n".join(patch) + ("\n" if patch else ""))

    print("%d elements changed, %s out of scope, %d new validation messages. Report: %s" % (
        len(rows), len(out_of_scope) if a.scope else "no scope,", len(new_v), a.report))
    sys.exit(2 if out_of_scope else 0)


if __name__ == "__main__":
    main()
